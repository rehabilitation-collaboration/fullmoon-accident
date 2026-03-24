"""11_phase5b_analyses.py
Phase 5b supplementary analyses: threshold justification.
1. GAM/spline: nonlinear cloud cover × full moon interaction
2. Split-half validation: 2019-2022 vs 2023-2024
"""

import pandas as pd
import numpy as np
from pathlib import Path
from statsmodels.discrete.conditional_models import ConditionalPoisson
import warnings

warnings.filterwarnings("ignore")

CATEGORIES = ["pedestrian", "bicycle", "motorcycle", "car_car", "single"]
RESULTS = Path("output/results")


def load_night():
    df = pd.read_parquet("data/processed/accidents_analysis.parquet")
    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night = night[night["accident_category"].isin(CATEGORIES)]
    night["date"] = night["occurred_at"].dt.normalize()
    night["year"] = night["occurred_at"].dt.year
    night = night[night["year"] >= 2019]
    return night


def make_ref(night_df):
    ref = night_df.groupby("date").agg(
        moon_illumination=("moon_illumination", "first"),
        is_full_moon=("is_full_moon", "first"),
        moon_phase_label=("moon_phase_label", "first"),
        cloud_cover_jma=("cloud_cover_jma", "mean"),
        effective_moonlight=("effective_moonlight", "mean"),
        is_holiday=("is_holiday", "first"),
    ).reset_index()
    ref["year"] = ref["date"].dt.year
    ref["month"] = ref["date"].dt.month
    ref["weekday"] = ref["date"].dt.weekday
    ref["stratum"] = (ref["year"] - 2019) * 84 + (ref["month"] - 1) * 7 + ref["weekday"]
    return ref.dropna(subset=["cloud_cover_jma"])


def make_daily(night_df, ref):
    cts = night_df.groupby("date").size().reset_index(name="count")
    daily = ref.merge(cts, on="date", how="left")
    daily["count"] = daily["count"].fillna(0).astype(int)
    valid = daily["stratum"].value_counts()
    return daily[daily["stratum"].isin(valid[valid >= 2].index)]


def filter_ref_weather(ref, cloud_lo=None, cloud_hi=None):
    mask = pd.Series(True, index=ref.index)
    if cloud_lo is not None:
        mask &= ref["cloud_cover_jma"] > cloud_lo
    if cloud_hi is not None:
        mask &= ref["cloud_cover_jma"] <= cloud_hi
    r = ref[mask].copy()
    valid = r["stratum"].value_counts()
    return r[r["stratum"].isin(valid[valid >= 2].index)]


def fit_m5(daily, label):
    d = daily.reset_index(drop=True)
    X = np.column_stack([
        d["is_full_moon"].astype(float).values,
        d["cloud_cover_jma"].values,
        d["is_holiday"].astype(float).values,
    ])
    try:
        res = ConditionalPoisson(
            d["count"].values, X, groups=d["stratum"].values
        ).fit(disp=False)
        return {
            "analysis": label,
            "rr": np.exp(res.params[0]),
            "rr_lo": np.exp(res.params[0] - 1.96 * res.bse[0]),
            "rr_hi": np.exp(res.params[0] + 1.96 * res.bse[0]),
            "p": res.pvalues[0],
            "n_events": int(d["count"].sum()),
            "n_dates": len(d),
            "n_strata": d["stratum"].nunique(),
            "llf": res.llf,
        }
    except Exception as e:
        print(f"  WARNING {label}: {e}")
        return None


# ── Analysis 1: GAM / Spline nonlinearity test ──────────────────────────────

def run_gam_analysis(night_df, ref):
    """
    Test nonlinear cloud cover × full moon interaction.
    Approach 1: Restricted cubic splines via statsmodels BSplines
    Approach 2: Piecewise linear at threshold 7 vs linear interaction
    Both use Poisson GLM with stratum offset (approximate case-crossover).
    """
    import statsmodels.api as sm
    from patsy import dmatrix
    from scipy.stats import chi2

    daily = make_daily(night_df, ref)
    d = daily.reset_index(drop=True)

    print("=" * 60)
    print("ANALYSIS 1: NONLINEARITY TEST (SPLINE & PIECEWISE)")
    print("=" * 60)

    # Prepare data
    fm = d["is_full_moon"].astype(float).values
    cloud = d["cloud_cover_jma"].values
    holiday = d["is_holiday"].astype(float).values
    y = d["count"].values

    strata_means = d.groupby("stratum")["count"].transform("mean")
    offset = np.log(strata_means.values + 0.1)

    # ── Model A: Linear interaction (baseline) ──
    print("\n--- Model A: Linear fm × cloud interaction ---")
    X_a = np.column_stack([fm, cloud, holiday, fm * cloud])
    X_a = sm.add_constant(X_a)
    m_a = sm.GLM(y, X_a, family=sm.families.Poisson(),
                 offset=offset).fit(disp=False)
    print(f"  AIC: {m_a.aic:.1f}, Deviance: {m_a.deviance:.1f}")
    print(f"  fm×cloud coef: {m_a.params[4]:.6f}, p={m_a.pvalues[4]:.4f}")

    # ── Model B: Restricted cubic splines for cloud × fm interaction ──
    print("\n--- Model B: B-spline for cloud × fm interaction ---")
    # Create B-spline basis for cloud cover (knots at 3, 5, 7, 9)
    cloud_bs = np.array(dmatrix(
        "bs(cloud, knots=[3, 5, 7, 9], degree=3, include_intercept=False)",
        {"cloud": cloud}
    ))
    # Interaction: fm × each spline basis
    fm_cloud_bs = fm[:, None] * cloud_bs
    X_b = np.column_stack([fm, cloud_bs, holiday, fm_cloud_bs])
    X_b = sm.add_constant(X_b)
    m_b = sm.GLM(y, X_b, family=sm.families.Poisson(),
                 offset=offset).fit(disp=False)
    print(f"  AIC: {m_b.aic:.1f}, Deviance: {m_b.deviance:.1f}")
    print(f"  df_model: {m_b.df_model}")

    # LR test: spline interaction vs linear interaction
    lr_ab = m_a.deviance - m_b.deviance
    df_ab = m_b.df_model - m_a.df_model
    p_ab = chi2.sf(lr_ab, df_ab)
    print(f"\n  LR test (linear vs spline interaction):")
    print(f"    Statistic: {lr_ab:.2f}, df: {df_ab}, p: {p_ab:.6f}")
    if p_ab < 0.05:
        print("    → Spline interaction significantly better → nonlinearity confirmed")
    else:
        print("    → No significant nonlinearity detected by spline test")

    # ── Model C: Piecewise linear at threshold 7 ──
    print("\n--- Model C: Piecewise linear at threshold 7 ---")
    cloud_le7 = np.clip(7 - cloud, 0, None)
    cloud_gt7 = np.clip(cloud - 7, 0, None)
    X_c = np.column_stack([
        fm, cloud_le7, cloud_gt7, holiday,
        fm * cloud_le7, fm * cloud_gt7
    ])
    X_c = sm.add_constant(X_c)
    m_c = sm.GLM(y, X_c, family=sm.families.Poisson(),
                 offset=offset).fit(disp=False)
    print(f"  AIC: {m_c.aic:.1f}, Deviance: {m_c.deviance:.1f}")
    print(f"  fm×cloud_le7 coef: {m_c.params[5]:.6f}, p={m_c.pvalues[5]:.4f}")
    print(f"  fm×cloud_gt7 coef: {m_c.params[6]:.6f}, p={m_c.pvalues[6]:.4f}")

    # LR test: piecewise vs linear
    lr_ac = m_a.deviance - m_c.deviance
    df_ac = m_c.df_model - m_a.df_model
    p_ac = chi2.sf(lr_ac, df_ac)
    print(f"\n  LR test (linear vs piecewise at 7):")
    print(f"    Statistic: {lr_ac:.2f}, df: {df_ac}, p: {p_ac:.6f}")

    # ── Model D: Piecewise linear — scan multiple thresholds ──
    print("\n--- Model D: Optimal threshold search (AIC) ---")
    best_aic = m_a.aic
    best_thresh = None
    thresh_results = []
    for thresh in np.arange(4.0, 9.5, 0.5):
        c_lo = np.clip(thresh - cloud, 0, None)
        c_hi = np.clip(cloud - thresh, 0, None)
        X_t = np.column_stack([fm, c_lo, c_hi, holiday, fm * c_lo, fm * c_hi])
        X_t = sm.add_constant(X_t)
        m_t = sm.GLM(y, X_t, family=sm.families.Poisson(),
                     offset=offset).fit(disp=False)
        thresh_results.append({"threshold": thresh, "aic": m_t.aic,
                               "deviance": m_t.deviance})
        if m_t.aic < best_aic:
            best_aic = m_t.aic
            best_thresh = thresh
    for tr in thresh_results:
        marker = " ← best" if tr["threshold"] == best_thresh else ""
        print(f"    Threshold {tr['threshold']:.1f}: AIC={tr['aic']:.1f}{marker}")
    print(f"  Best threshold: {best_thresh} (AIC={best_aic:.1f})")
    print(f"  Linear model AIC: {m_a.aic:.1f}")

    # ── AIC summary ──
    print("\n--- AIC Summary ---")
    print(f"  Model A (linear interaction):  {m_a.aic:.1f}")
    print(f"  Model B (spline interaction):  {m_b.aic:.1f}")
    print(f"  Model C (piecewise at 7):      {m_c.aic:.1f}")
    delta_ab = m_a.aic - m_b.aic
    delta_ac = m_a.aic - m_c.aic
    print(f"  ΔAIC A-B (spline):   {delta_ab:.1f} (positive = spline better)")
    print(f"  ΔAIC A-C (piecewise): {delta_ac:.1f} (positive = piecewise better)")

    # ── Partial dependence: full moon effect across cloud cover levels ──
    print("\n--- Partial dependence: Full moon RR by cloud cover ---")
    results_pd = []
    for c_level in range(0, 11):
        ref_c = filter_ref_weather(ref, cloud_lo=max(0, c_level - 0.5),
                                   cloud_hi=c_level + 0.5)
        if len(ref_c) < 30:
            continue
        d_c = make_daily(night_df, ref_c)
        if len(d_c) < 30:
            continue
        r = fit_m5(d_c, f"cloud_{c_level}")
        if r:
            results_pd.append({"cloud_level": c_level, **r})
            print(f"  Cloud={c_level}: RR={r['rr']:.3f} [{r['rr_lo']:.3f}-{r['rr_hi']:.3f}] "
                  f"p={r['p']:.4f} N={r['n_events']:,}")

    if results_pd:
        pd.DataFrame(results_pd).to_csv(
            RESULTS / "gam_partial_dependence.csv", index=False
        )

    return {
        "aic_linear": m_a.aic,
        "aic_spline": m_b.aic,
        "aic_piecewise": m_c.aic,
        "lr_spline_stat": lr_ab,
        "lr_spline_df": df_ab,
        "lr_spline_p": p_ab,
        "lr_piecewise_stat": lr_ac,
        "lr_piecewise_df": df_ac,
        "lr_piecewise_p": p_ac,
        "best_aic_threshold": best_thresh,
    }


# ── Analysis 2: Split-half validation ────────────────────────────────────────

def run_split_validation(night_df, ref):
    """
    Split validation: fit on 2019-2022, validate on 2023-2024.
    Test whether the cloud ≤7 threshold and bidirectional effect replicate.
    """
    print("\n" + "=" * 60)
    print("ANALYSIS 2: SPLIT-HALF VALIDATION")
    print("=" * 60)

    results = []

    for period_name, years in [("Training (2019-2022)", [2019, 2020, 2021, 2022]),
                                ("Validation (2023-2024)", [2023, 2024])]:
        print(f"\n--- {period_name} ---")
        night_sub = night_df[night_df["year"].isin(years)]
        ref_sub = make_ref(night_sub)

        # Overall
        daily_all = make_daily(night_sub, ref_sub)
        r_all = fit_m5(daily_all, f"{period_name}|overall")
        if r_all:
            results.append(r_all)
            print(f"  Overall: RR={r_all['rr']:.3f} [{r_all['rr_lo']:.3f}-{r_all['rr_hi']:.3f}] "
                  f"p={r_all['p']:.4f} N={r_all['n_events']:,}")

        # Cloud ≤7
        ref_clear = filter_ref_weather(ref_sub, cloud_hi=7)
        daily_clear = make_daily(night_sub, ref_clear)
        r_clear = fit_m5(daily_clear, f"{period_name}|cloud_le7")
        if r_clear:
            results.append(r_clear)
            print(f"  Cloud ≤7: RR={r_clear['rr']:.3f} [{r_clear['rr_lo']:.3f}-{r_clear['rr_hi']:.3f}] "
                  f"p={r_clear['p']:.4f} N={r_clear['n_events']:,}")

        # Cloud >7
        ref_cloudy = filter_ref_weather(ref_sub, cloud_lo=7)
        daily_cloudy = make_daily(night_sub, ref_cloudy)
        r_cloudy = fit_m5(daily_cloudy, f"{period_name}|cloud_gt7")
        if r_cloudy:
            results.append(r_cloudy)
            print(f"  Cloud >7: RR={r_cloudy['rr']:.3f} [{r_cloudy['rr_lo']:.3f}-{r_cloudy['rr_hi']:.3f}] "
                  f"p={r_cloudy['p']:.4f} N={r_cloudy['n_events']:,}")

    if results:
        df_results = pd.DataFrame(results)
        df_results.to_csv(RESULTS / "split_validation.csv", index=False)

    # Summary
    print("\n--- Replication assessment ---")
    training_clear = [r for r in results if "2019-2022" in r["analysis"] and "le7" in r["analysis"]]
    validation_clear = [r for r in results if "2023-2024" in r["analysis"] and "le7" in r["analysis"]]
    training_cloudy = [r for r in results if "2019-2022" in r["analysis"] and "gt7" in r["analysis"]]
    validation_cloudy = [r for r in results if "2023-2024" in r["analysis"] and "gt7" in r["analysis"]]

    if training_clear and validation_clear:
        t, v = training_clear[0], validation_clear[0]
        same_direction = (t["rr"] > 1 and v["rr"] > 1) or (t["rr"] < 1 and v["rr"] < 1)
        both_sig = t["p"] < 0.05 and v["p"] < 0.05
        print(f"  Cloud ≤7: Training RR={t['rr']:.3f}, Validation RR={v['rr']:.3f}")
        print(f"    Same direction: {'YES' if same_direction else 'NO'}")
        print(f"    Both significant: {'YES' if both_sig else 'NO'}")

    if training_cloudy and validation_cloudy:
        t, v = training_cloudy[0], validation_cloudy[0]
        same_direction = (t["rr"] > 1 and v["rr"] > 1) or (t["rr"] < 1 and v["rr"] < 1)
        both_sig = t["p"] < 0.05 and v["p"] < 0.05
        print(f"  Cloud >7: Training RR={t['rr']:.3f}, Validation RR={v['rr']:.3f}")
        print(f"    Same direction: {'YES' if same_direction else 'NO'}")
        print(f"    Both significant: {'YES' if both_sig else 'NO'}")

    return results


# ── Analysis 3: Additional threshold scan ─────────────────────────────────────

def run_threshold_scan(night_df, ref):
    """Fine-grained threshold scan to identify optimal breakpoint."""
    print("\n" + "=" * 60)
    print("ANALYSIS 3: FINE-GRAINED THRESHOLD SCAN")
    print("=" * 60)

    results = []
    for thresh in np.arange(3.0, 9.5, 0.5):
        ref_lo = filter_ref_weather(ref, cloud_hi=thresh)
        ref_hi = filter_ref_weather(ref, cloud_lo=thresh)

        d_lo = make_daily(night_df, ref_lo)
        d_hi = make_daily(night_df, ref_hi)

        r_lo = fit_m5(d_lo, f"≤{thresh}")
        r_hi = fit_m5(d_hi, f">{thresh}")

        if r_lo and r_hi:
            row = {
                "threshold": thresh,
                "rr_clear": r_lo["rr"],
                "p_clear": r_lo["p"],
                "n_clear": r_lo["n_events"],
                "rr_cloudy": r_hi["rr"],
                "p_cloudy": r_hi["p"],
                "n_cloudy": r_hi["n_events"],
                "rr_diff": r_lo["rr"] - r_hi["rr"],
            }
            results.append(row)
            print(f"  Threshold {thresh:.1f}: "
                  f"≤ RR={r_lo['rr']:.3f} (p={r_lo['p']:.4f}), "
                  f"> RR={r_hi['rr']:.3f} (p={r_hi['p']:.4f}), "
                  f"Δ={r_lo['rr'] - r_hi['rr']:.3f}")

    if results:
        df = pd.DataFrame(results)
        df.to_csv(RESULTS / "threshold_scan.csv", index=False)
        best = df.loc[df["rr_diff"].idxmax()]
        print(f"\n  Maximum separation at threshold {best['threshold']:.1f}: "
              f"ΔRR = {best['rr_diff']:.3f}")

    return results


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    print("Loading data...")
    night = load_night()
    ref = make_ref(night)
    print(f"  {len(night):,} night accidents, {len(ref)} dates, "
          f"{ref['stratum'].nunique()} strata")

    # 1. GAM / spline
    gam_results = run_gam_analysis(night, ref)

    # 2. Split validation
    split_results = run_split_validation(night, ref)

    # 3. Threshold scan
    scan_results = run_threshold_scan(night, ref)

    print("\n" + "=" * 60)
    print("ALL PHASE 5b ANALYSES COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
