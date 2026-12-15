"""Conditional Poisson regression (time-stratified case-crossover) with standard errors clustered by lunar cycle
(cluster-robust sandwich, G/(G-1), t on G-1 degrees of freedom); the planned Pearson-scaled covariance is kept for
reporting (planned()). The conditional likelihood is written out instead of using statsmodels' ConditionalPoisson,
which silently drops strata whose counts are all equal; those strata carry information in a Poisson model.
Also a negative binomial check with alpha estimated by profile likelihood."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import norm, t as student_t
import statsmodels.api as sm

import config as C


def informative(d: pd.DataFrame) -> pd.DataFrame:
    """Keep strata with at least two rows and at least one event; the others carry no information."""
    g = d.groupby("stratum")["count"]
    keep = (g.transform("size") >= 2) & (g.transform("sum") > 0)
    return d[keep].reset_index(drop=True)


def conditional_poisson(d: pd.DataFrame, cols: list[str], cluster: str | None = None, max_iter: int = 100) -> dict:
    """Newton-Raphson on the conditional (within-stratum multinomial) likelihood.

    V is the covariance used for inference: with cluster (a column of d), the cluster-robust sandwich built from the
    per-row scores (x - stratum mean) * (y - mu), times G/(G-1), with t on G-1 degrees of freedom in contrast();
    without it, the model covariance scaled by the Pearson dispersion."""
    X = d[cols].astype(float).to_numpy()
    y = d["count"].astype(float).to_numpy()
    g, _ = pd.factorize(d["stratum"])
    G, k = g.max() + 1, X.shape[1]
    n_g = np.bincount(g, y, G)
    b = np.zeros(k)
    for _ in range(max_iter):
        e = X @ b
        w = np.exp(e - e.max())
        p = w / np.bincount(g, w, G)[g]
        xbar = np.column_stack([np.bincount(g, p * X[:, j], G) for j in range(k)])
        Z = X - xbar[g]
        mu = n_g[g] * p
        H = (Z * mu[:, None]).T @ Z
        step = np.linalg.solve(H, Z.T @ (y - mu))
        b = b + step
        if np.abs(step).max() < 1e-10:
            break
    else:
        raise RuntimeError("conditional Poisson did not converge")
    V = np.linalg.inv(H)
    df_resid = len(y) - G - k
    pos = mu > 0
    phi = float(((y[pos] - mu[pos]) ** 2 / mu[pos]).sum() / df_resid)
    llf = float((y[pos] * np.log(p[pos])).sum())
    out = {"cols": list(cols), "b": b, "V_model": V, "V": V * phi, "phi": phi, "df_resid": int(df_resid),
           "llf": llf, "n_rows": len(y), "n_strata": int(G), "n_events": int(y.sum())}
    if cluster is not None:
        c, _ = pd.factorize(d[cluster])
        n_c = int(c.max() + 1)
        S = np.zeros((n_c, k))
        np.add.at(S, c, Z * (y - mu)[:, None])
        out.update(V=n_c / (n_c - 1) * V @ (S.T @ S) @ V, n_clusters=n_c, df_t=n_c - 1)
    return out


def planned(fit: dict) -> dict:
    """The fit with the covariance of the plan (model covariance scaled by the Pearson dispersion, normal P)."""
    return {**{k: v for k, v in fit.items() if k != "df_t"}, "V": fit["V_model"] * fit["phi"]}


def contrast(fit: dict, weights: dict) -> dict:
    """Rate ratio, 95% interval and P for a linear combination of coefficients, from fit["V"] (t on df_t degrees
    of freedom when the fit is clustered, else normal)."""
    c = np.array([weights.get(name, 0.0) for name in fit["cols"]])
    est = float(c @ fit["b"])
    se = float(np.sqrt(c @ fit["V"] @ c))
    se_model = float(np.sqrt(c @ fit["V_model"] @ c))
    df = fit.get("df_t")
    crit = float(student_t.ppf(0.975, df)) if df else C.Z95
    p = float(2 * (student_t.sf(abs(est / se), df) if df else norm.sf(abs(est / se))))
    return {"rr": float(np.exp(est)), "lo": float(np.exp(est - crit * se)), "hi": float(np.exp(est + crit * se)),
            "p": p, "log_rr": est, "se": se, "se_model": se_model}


def negative_binomial(d: pd.DataFrame, cols: list[str]) -> dict:
    """NB2 with one indicator per stratum; alpha is the value that maximises the profile likelihood."""
    dummies = pd.get_dummies(d["stratum"], prefix="s", drop_first=False, dtype=float)
    X = pd.concat([d[cols].astype(float).reset_index(drop=True), dummies.reset_index(drop=True)], axis=1)
    y = d["count"].astype(float).to_numpy()

    def fit(alpha):
        return sm.GLM(y, X, family=sm.families.NegativeBinomial(alpha=alpha)).fit()

    opt = minimize_scalar(lambda la: -fit(np.exp(la)).llf, bounds=C.NB_LOG_ALPHA_BOUNDS, method="bounded",
                          options={"xatol": 1e-6})
    alpha = float(np.exp(opt.x))
    if not opt.success or np.isclose(opt.x, C.NB_LOG_ALPHA_BOUNDS).any():
        raise RuntimeError(f"negative binomial alpha not found inside the bounds (alpha={alpha})")
    res = fit(alpha)
    b, se = float(res.params[cols[0]]), float(res.bse[cols[0]])
    return {"rr": float(np.exp(b)), "lo": float(np.exp(b - C.Z95 * se)), "hi": float(np.exp(b + C.Z95 * se)),
            "p": float(2 * norm.sf(abs(b / se))), "alpha": alpha, "llf": float(res.llf)}
