"""Conditional Poisson regression (time-stratified case-crossover) with an overdispersion-scaled
standard error, and a negative binomial check.

The conditional Poisson likelihood is written out here rather than taken from
statsmodels' ConditionalPoisson, which silently drops strata whose counts are all equal.
Those strata do carry information in a Poisson model, so dropping them changes the estimate.
"""
import numpy as np
import pandas as pd
from scipy.stats import norm
import statsmodels.api as sm

import config as C


def informative(d: pd.DataFrame) -> pd.DataFrame:
    """Keep strata with at least two rows and at least one event; the others carry no information."""
    g = d.groupby("stratum")["count"]
    keep = (g.transform("size") >= 2) & (g.transform("sum") > 0)
    return d[keep].reset_index(drop=True)


def conditional_poisson(d: pd.DataFrame, cols: list[str], max_iter: int = 100) -> dict:
    """Newton-Raphson on the conditional (within-stratum multinomial) likelihood."""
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
    return {"cols": list(cols), "b": b, "V_model": V, "V": V * phi, "phi": phi, "df_resid": int(df_resid),
            "llf": llf, "n_rows": len(y), "n_strata": int(G), "n_events": int(y.sum())}


def contrast(fit: dict, weights: dict) -> dict:
    """Rate ratio, 95% interval and P for a linear combination of coefficients (overdispersion-scaled)."""
    c = np.array([weights.get(name, 0.0) for name in fit["cols"]])
    est = float(c @ fit["b"])
    se = float(np.sqrt(c @ fit["V"] @ c))
    se_model = float(np.sqrt(c @ fit["V_model"] @ c))
    return {"rr": float(np.exp(est)), "lo": float(np.exp(est - C.Z95 * se)), "hi": float(np.exp(est + C.Z95 * se)),
            "p": float(2 * norm.sf(abs(est / se))), "log_rr": est, "se": se, "se_model": se_model}


def negative_binomial(d: pd.DataFrame, cols: list[str]) -> dict:
    """NB2 with one indicator per stratum and the dispersion alpha estimated from the data."""
    dummies = pd.get_dummies(d["stratum"], prefix="s", drop_first=False, dtype=float)
    X = pd.concat([d[cols].astype(float).reset_index(drop=True), dummies.reset_index(drop=True)], axis=1)
    model = sm.NegativeBinomial(d["count"].astype(float).to_numpy(), X, loglike_method="nb2")
    res = model.fit(disp=False, maxiter=500, method="bfgs")
    res = model.fit(start_params=res.params, disp=False, maxiter=200, method="newton")
    b, se = float(res.params[cols[0]]), float(res.bse[cols[0]])
    return {"rr": float(np.exp(b)), "lo": float(np.exp(b - C.Z95 * se)), "hi": float(np.exp(b + C.Z95 * se)),
            "p": float(2 * norm.sf(abs(b / se))), "alpha": float(res.params["alpha"]),
            "converged": bool(res.mle_retvals.get("converged", False))}
