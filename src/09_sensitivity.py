"""09_sensitivity.py
Secondary analysis (negative binomial) and sensitivity analyses.
Confirms robustness of the primary case-crossover findings.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from statsmodels.discrete.conditional_models import ConditionalPoisson
import statsmodels.api as sm
import warnings

warnings.filterwarnings("ignore")

CATEGORIES = ["pedestrian", "bicycle", "motorcycle", "car_car", "single"]
REF_PHASE = "new_moon"
PHASE_ORDER = [
    "new_moon", "waxing_crescent", "first_quarter", "waxing_gibbous",
    "full_moon", "waning_gibbous", "last_quarter", "waning_crescent",
]
RESULTS = Path("output/results")


# ── Data ────────────────────────────────────────────────────────────────────
def load_data():
    df = pd.read_parquet("data/processed/accidents_analysis.parquet")
    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night = night[night["accident_category"].isin(CATEGORIES)]
    night["date"] = night["occurred_at"].dt.normalize()
    return night


def make_daily(night_df, distance_col=None, exclude_covid=False):
    """Aggregate to daily level with filters."""
    df = night_df
    if distance_col:
        df = df[df[distance_col] == True]
    if exclude_covid:
        df = df[~df["date"].dt.year.isin([2020, 2021])]

    ref = df.groupby("date").agg(
        count=("record_key", "size"),
        moon_illumination=("moon_illumination", "first"),
        is_full_moon=("is_full_moon", "first"),
        moon_phase_label=("moon_phase_label", "first"),
        cloud_cover_jma=("cloud_cover_jma", "mean"),
        cloud_cover_est=("cloud_cover_est", "mean"),
        effective_moonlight=("effective_moonlight", "mean"),
        is_holiday=("is_holiday", "first"),
    ).reset_index()
    ref["year"] = ref["date"].dt.year
    ref["month"] = ref["date"].dt.month
    ref["weekday"] = ref["date"].dt.weekday
    ref["stratum"] = (
        (ref["year"] - 2019) * 84 + (ref["month"] - 1) * 7 + ref["weekday"]
    )
    return ref.dropna(subset=["cloud_cover_jma"])


# ── Negative Binomial (Secondary) ──────────────────────────────────────────
def run_negbin(daily, label):
    """Negative binomial regression on daily counts (Tyndall approach)."""
    # Design matrix: is_full_moon + cloud + holiday + month dummies + weekday
    #                + year trend
    daily = daily.copy()
    results = []

    # Create covariates
    X_parts = {
        "is_full_moon": daily["is_full_moon"].astype(float),
        "cloud_cover_jma": daily["cloud_cover_jma"],
        "is_holiday": daily["is_holiday"].astype(float),
        "year_trend": daily["year"] - 2019,
    }
    for m in range(2, 13):
        X_parts[f"month_{m}"] = (daily["month"] == m).astype(float)
    for w in range(1, 7):
        X_parts[f"weekday_{w}"] = (daily["weekday"] == w).astype(float)

    X = pd.DataFrame(X_parts)
    X = sm.add_constant(X)
    y = daily["count"]

    try:
        model = sm.GLM(y, X, family=sm.families.NegativeBinomial()).fit(disp=False)
        idx = list(X.columns).index("is_full_moon")
        coef = model.params.iloc[idx]
        se = model.bse.iloc[idx]
        results.append({
            "variable": "is_full_moon",
            "coef": coef, "se": se,
            "rr": np.exp(coef),
            "rr_lo": np.exp(coef - 1.96 * se),
            "rr_hi": np.exp(coef + 1.96 * se),
            "p": model.pvalues.iloc[idx],
            "n_days": len(daily),
            "n_events": int(daily["count"].sum()),
            "analysis": label,
        })
    except Exception as e:
        print(f"  WARNING {label}: {e}")

    # Also effective_moonlight model
    X2_parts = {
        "effective_moonlight": daily["effective_moonlight"],
        "cloud_cover_jma": daily["cloud_cover_jma"],
        "is_holiday": daily["is_holiday"].astype(float),
        "year_trend": daily["year"] - 2019,
    }
    for m in range(2, 13):
        X2_parts[f"month_{m}"] = (daily["month"] == m).astype(float)
    for w in range(1, 7):
        X2_parts[f"weekday_{w}"] = (daily["weekday"] == w).astype(float)

    X2 = pd.DataFrame(X2_parts)
    X2 = sm.add_constant(X2)

    try:
        model2 = sm.GLM(y, X2, family=sm.families.NegativeBinomial()).fit(disp=False)
        idx2 = list(X2.columns).index("effective_moonlight")
        coef2 = model2.params.iloc[idx2]
        se2 = model2.bse.iloc[idx2]
        results.append({
            "variable": "effective_moonlight",
            "coef": coef2, "se": se2,
            "rr": np.exp(coef2),
            "rr_lo": np.exp(coef2 - 1.96 * se2),
            "rr_hi": np.exp(coef2 + 1.96 * se2),
            "p": model2.pvalues.iloc[idx2],
            "n_days": len(daily),
            "n_events": int(daily["count"].sum()),
            "analysis": label + "_EML",
        })
    except Exception as e:
        print(f"  WARNING {label}_EML: {e}")

    return results


# ── Case-crossover (reused from 08) ────────────────────────────────────────
def fit_cco(daily, label):
    """Fit case-crossover (conditional Poisson) with is_full_moon + covariates."""
    daily = daily.reset_index(drop=True)
    valid = daily["stratum"].value_counts()
    d = daily[daily["stratum"].isin(valid[valid >= 2].index)].reset_index(drop=True)
    if len(d) < 10:
        return None
    X = np.column_stack([
        d["is_full_moon"].astype(float).values,
        d["cloud_cover_jma"].values,
        d["is_holiday"].astype(float).values,
    ])
    try:
        res = ConditionalPoisson(
            d["count"].values, X, groups=d["stratum"].values
        ).fit(disp=False)
        fm_idx = 0
        return {
            "variable": "is_full_moon",
            "coef": res.params[fm_idx], "se": res.bse[fm_idx],
            "rr": np.exp(res.params[fm_idx]),
            "rr_lo": np.exp(res.params[fm_idx] - 1.96 * res.bse[fm_idx]),
            "rr_hi": np.exp(res.params[fm_idx] + 1.96 * res.bse[fm_idx]),
            "p": res.pvalues[fm_idx],
            "n_days": len(d),
            "n_events": int(d["count"].sum()),
            "analysis": label,
        }
    except Exception as e:
        print(f"  WARNING {label}: {e}")
        return None


# ── Main ────────────────────────────────────────────────────────────────────
def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    print("Loading data...")
    night = load_data()
    all_results = []

    # 1. Secondary: Negative Binomial
    print("\n== Secondary: Negative Binomial Regression ==")
    daily_all = make_daily(night)
    nb_results = run_negbin(daily_all, "NB_all")
    all_results.extend(nb_results)
    for r in nb_results:
        print(f"  {r['analysis']}: RR={r['rr']:.4f} [{r['rr_lo']:.4f}, "
              f"{r['rr_hi']:.4f}] p={r['p']:.4f}")

    # 2. Distance threshold sensitivity (case-crossover)
    print("\n== Sensitivity: Distance Threshold ==")
    for dist in [10, 30, 50]:
        col = f"within_{dist}km"
        daily = make_daily(night, distance_col=col)
        r = fit_cco(daily, f"CCO_dist_{dist}km")
        if r:
            all_results.append(r)
            print(f"  {dist}km: RR={r['rr']:.4f} [{r['rr_lo']:.4f}, "
                  f"{r['rr_hi']:.4f}] p={r['p']:.4f} N={r['n_events']:,}")

    # 3. COVID exclusion
    print("\n== Sensitivity: COVID Exclusion (2020-2021) ==")
    daily_nocovid = make_daily(night, exclude_covid=True)
    r = fit_cco(daily_nocovid, "CCO_no_COVID")
    if r:
        all_results.append(r)
        print(f"  No COVID: RR={r['rr']:.4f} [{r['rr_lo']:.4f}, "
              f"{r['rr_hi']:.4f}] p={r['p']:.4f} N={r['n_events']:,}")
    nb_nocovid = run_negbin(daily_nocovid, "NB_no_COVID")
    all_results.extend(nb_nocovid)

    # 4. Cloud cover threshold variation
    print("\n== Sensitivity: Cloud Threshold ==")
    for thresh in [3, 5, 7]:
        daily = make_daily(night)
        d_clear = daily[daily["cloud_cover_jma"] <= thresh].copy()
        r = fit_cco(d_clear, f"CCO_clear_le{thresh}")
        if r:
            all_results.append(r)
            print(f"  Clear <= {thresh}: RR={r['rr']:.4f} [{r['rr_lo']:.4f}, "
                  f"{r['rr_hi']:.4f}] p={r['p']:.4f} N={r['n_events']:,}")

    # 5. NPA weather estimate vs JMA cloud cover
    print("\n== Sensitivity: NPA vs JMA Cloud Cover ==")
    daily_npa = make_daily(night).dropna(subset=["cloud_cover_est"]).reset_index(drop=True)
    valid = daily_npa["stratum"].value_counts()
    d_npa = daily_npa[daily_npa["stratum"].isin(
        valid[valid >= 2].index
    )].reset_index(drop=True)
    X_npa = np.column_stack([
        d_npa["is_full_moon"].astype(float).values,
        d_npa["cloud_cover_est"].values,
        d_npa["is_holiday"].astype(float).values,
    ])
    try:
        res = ConditionalPoisson(
            d_npa["count"].values, X_npa, groups=d_npa["stratum"].values,
        ).fit(disp=False)
        r_npa = {
            "variable": "is_full_moon",
            "coef": res.params[0], "se": res.bse[0],
            "rr": np.exp(res.params[0]),
            "rr_lo": np.exp(res.params[0] - 1.96 * res.bse[0]),
            "rr_hi": np.exp(res.params[0] + 1.96 * res.bse[0]),
            "p": res.pvalues[0],
            "n_days": len(d_npa),
            "n_events": int(d_npa["count"].sum()),
            "analysis": "CCO_NPA_cloud",
        }
        all_results.append(r_npa)
        print(f"  NPA cloud: RR={r_npa['rr']:.4f} [{r_npa['rr_lo']:.4f}, "
              f"{r_npa['rr_hi']:.4f}] p={r_npa['p']:.4f}")
    except Exception as e:
        print(f"  WARNING NPA cloud: {e}")

    # Save results
    results_df = pd.DataFrame(all_results)
    results_df.to_csv(RESULTS / "sensitivity_results.csv", index=False)

    # Summary table
    print("\n== Sensitivity Summary ==")
    print(results_df[["analysis", "variable", "rr", "rr_lo", "rr_hi", "p",
                       "n_events"]].to_string(index=False, float_format="%.4f"))


if __name__ == "__main__":
    main()
