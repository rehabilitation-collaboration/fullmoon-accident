"""08_case_crossover.py
Primary analysis: Case-crossover design with conditional Poisson regression.
Tests moon phase effect on nighttime traffic accidents in Japan (2019-2024).
Method: Conditional Poisson = case-crossover (Armstrong et al. 2014, Epidemiology).
Strata: year x month x weekday (time-stratified bidirectional design).
"""

import pandas as pd
import numpy as np
from pathlib import Path
from statsmodels.discrete.conditional_models import ConditionalPoisson
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore")

# ── Config ──────────────────────────────────────────────────────────────────
CATEGORIES = ["pedestrian", "bicycle", "motorcycle", "car_car", "single"]
PHASE_ORDER = [
    "new_moon", "waxing_crescent", "first_quarter", "waxing_gibbous",
    "full_moon", "waning_gibbous", "last_quarter", "waning_crescent",
]
REF_PHASE = "new_moon"
CLOUD_THRESHOLD = 5.0
RESULTS = Path("output/results")

MODELS = {
    "M1_unadjusted":  ["phase_dummies"],
    "M2_adjusted":    ["phase_dummies", "cloud_cover_jma", "is_holiday"],
    "M3_interaction": ["phase_dummies", "cloud_cover_jma", "is_holiday",
                       "phase_x_cloud"],
    "M4_continuous":  ["effective_moonlight", "cloud_cover_jma", "is_holiday"],
    "M5_binary":      ["is_full_moon", "cloud_cover_jma", "is_holiday"],
}


# ── Data ────────────────────────────────────────────────────────────────────
def load_data():
    df = pd.read_parquet("data/processed/accidents_analysis.parquet")
    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night = night[night["accident_category"].isin(CATEGORIES)]
    night["date"] = night["occurred_at"].dt.normalize()
    return night


def make_ref(night_df):
    """Daily reference: one row per date with moon/weather/calendar."""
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
    ref["stratum"] = (
        (ref["year"] - 2019) * 84 + (ref["month"] - 1) * 7 + ref["weekday"]
    )
    return ref.dropna(subset=["cloud_cover_jma"])


# ── Counting & Modeling ─────────────────────────────────────────────────────
def make_daily(night_df, ref, category=None, age_min=None, age_max=None):
    """Count filtered accidents per day, merge onto reference."""
    df = night_df
    if category:
        df = df[df["accident_category"] == category]
    if age_min is not None:
        df = df[df["age_a"] >= age_min]
    if age_max is not None:
        df = df[df["age_a"] < age_max]
    cts = df.groupby("date").size().reset_index(name="count")
    daily = ref.merge(cts, on="date", how="left")
    daily["count"] = daily["count"].fillna(0).astype(int)
    valid = daily["stratum"].value_counts()
    return daily[daily["stratum"].isin(valid[valid >= 2].index)]


def filter_ref_weather(ref, cloud_lo=None, cloud_hi=None):
    """Filter reference by cloud cover range, validate strata."""
    mask = pd.Series(True, index=ref.index)
    if cloud_lo is not None:
        mask &= ref["cloud_cover_jma"] > cloud_lo
    if cloud_hi is not None:
        mask &= ref["cloud_cover_jma"] <= cloud_hi
    r = ref[mask].copy()
    valid = r["stratum"].value_counts()
    return r[r["stratum"].isin(valid[valid >= 2].index)]


def build_X(daily, spec):
    """Design matrix from variable specification."""
    parts, names = [], []
    for item in spec:
        if item == "phase_dummies":
            for p in PHASE_ORDER:
                if p != REF_PHASE:
                    parts.append(
                        (daily["moon_phase_label"] == p).astype(float).values
                    )
                    names.append(p)
        elif item == "phase_x_cloud":
            for p in PHASE_ORDER:
                if p != REF_PHASE:
                    v = (
                        (daily["moon_phase_label"] == p).astype(float).values
                        * daily["cloud_cover_jma"].values
                    )
                    parts.append(v)
                    names.append(f"{p}_x_cloud")
        else:
            parts.append(daily[item].astype(float).values)
            names.append(item)
    return np.column_stack(parts), names


def fit(daily, spec, label):
    """Fit conditional Poisson, return result DataFrame or None."""
    X, names = build_X(daily, spec)
    try:
        res = ConditionalPoisson(
            daily["count"].values, X, groups=daily["stratum"].values
        ).fit(disp=False)
        return pd.DataFrame({
            "variable": names,
            "coef": res.params,
            "se": res.bse,
            "rr": np.exp(res.params),
            "rr_lo": np.exp(res.params - 1.96 * res.bse),
            "rr_hi": np.exp(res.params + 1.96 * res.bse),
            "p": res.pvalues,
            "n_days": len(daily),
            "n_events": int(daily["count"].sum()),
            "llf": res.llf,
            "model": label,
        })
    except Exception as e:
        print(f"  WARNING {label}: {e}")
        return None


# ── Analysis Runners ────────────────────────────────────────────────────────
def run_primary(night_df, ref):
    """5 primary models on all-category nighttime accidents."""
    daily = make_daily(night_df, ref)
    results = []
    for name, spec in MODELS.items():
        print(f"  {name}...")
        r = fit(daily, spec, name)
        if r is not None:
            results.append(r)
    return pd.concat(results, ignore_index=True)


def run_subgroups(night_df, ref):
    """Subgroup: category, age, weather, category x weather."""
    results = []

    # By category (adjusted phase + binary)
    print("  By category...")
    for cat in CATEGORIES:
        daily = make_daily(night_df, ref, category=cat)
        for mname in ["M2_adjusted", "M5_binary"]:
            r = fit(daily, MODELS[mname], f"cat:{cat}|{mname}")
            if r is not None:
                results.append(r)

    # By age
    print("  By age...")
    for label, amin, amax in [("age:>=65", 65, None), ("age:<65", None, 65)]:
        r = fit(
            make_daily(night_df, ref, age_min=amin, age_max=amax),
            MODELS["M5_binary"], label,
        )
        if r is not None:
            results.append(r)

    # By weather (date-level split)
    print("  By weather...")
    for wlabel, lo, hi in [
        ("weather:clear", None, CLOUD_THRESHOLD),
        ("weather:cloudy", CLOUD_THRESHOLD, None),
    ]:
        ref_w = filter_ref_weather(ref, lo, hi)
        r = fit(make_daily(night_df, ref_w), MODELS["M5_binary"], wlabel)
        if r is not None:
            results.append(r)

    # Category x weather (key finding)
    print("  By category x weather...")
    for cat in CATEGORIES:
        for wlabel, lo, hi in [
            ("clear", None, CLOUD_THRESHOLD),
            ("cloudy", CLOUD_THRESHOLD, None),
        ]:
            ref_w = filter_ref_weather(ref, lo, hi)
            r = fit(
                make_daily(night_df, ref_w, category=cat),
                MODELS["M5_binary"], f"{cat}|{wlabel}",
            )
            if r is not None:
                results.append(r)

    return pd.concat(results, ignore_index=True) if results else pd.DataFrame()


# ── Visualization ───────────────────────────────────────────────────────────
def forest_plot(df, filename, title):
    """Forest plot of is_full_moon RR."""
    fm = df[df["variable"] == "is_full_moon"].copy()
    if fm.empty:
        return
    fig, ax = plt.subplots(figsize=(10, max(4, len(fm) * 0.45 + 1)))
    y = range(len(fm))
    ax.errorbar(
        fm["rr"].values, y,
        xerr=[fm["rr"].values - fm["rr_lo"].values,
              fm["rr_hi"].values - fm["rr"].values],
        fmt="o", color="#2c3e50", capsize=3, ms=6, lw=1.2,
    )
    ax.axvline(1.0, color="crimson", ls="--", alpha=0.6, lw=0.8)
    ax.set_yticks(list(y))
    ax.set_yticklabels(fm["model"].values, fontsize=9)
    ax.set_xlabel("Rate Ratio (95% CI)")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.invert_yaxis()
    xmax = fm["rr_hi"].max()
    for i, (_, row) in enumerate(fm.iterrows()):
        sig = " *" if row["p"] < 0.05 else ""
        ax.text(
            xmax + 0.005, i,
            f'{row["rr"]:.3f} [{row["rr_lo"]:.3f}, {row["rr_hi"]:.3f}]{sig}',
            va="center", fontsize=8, family="monospace",
        )
    plt.tight_layout()
    fig.savefig(RESULTS / filename, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  -> {RESULTS / filename}")


# ── Main ────────────────────────────────────────────────────────────────────
def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    print("Loading data...")
    night = load_data()
    ref = make_ref(night)
    print(f"  {len(night):,} night accidents, {len(ref)} dates, "
          f"{ref['stratum'].nunique()} strata")

    print("\n== Primary Analysis ==")
    primary = run_primary(night, ref)
    primary.to_csv(RESULTS / "primary_models.csv", index=False)

    print("\n== Subgroup Analyses ==")
    subgroups = run_subgroups(night, ref)
    subgroups.to_csv(RESULTS / "subgroup_results.csv", index=False)

    all_res = pd.concat([primary, subgroups], ignore_index=True)
    all_res.to_csv(RESULTS / "all_results.csv", index=False)

    # Forest plots
    print("\n== Forest Plots ==")
    mask_sub = all_res["model"].str.match(
        r"^(M5_binary|cat:.*M5|age:|weather:)"
    )
    forest_plot(
        all_res[mask_sub], "forest_subgroups.png",
        "Full Moon Effect on Nighttime Accidents",
    )
    mask_cw = all_res["model"].str.contains(r"\|clear|\|cloudy")
    forest_plot(
        all_res[mask_cw], "forest_cat_weather.png",
        "Full Moon Effect by Category and Weather",
    )

    # Summary
    print("\n== Key Results: Full Moon Rate Ratios ==")
    fm = all_res[all_res["variable"] == "is_full_moon"]
    if not fm.empty:
        cols = ["model", "rr", "rr_lo", "rr_hi", "p", "n_events"]
        print(fm[cols].to_string(index=False, float_format="%.4f"))


if __name__ == "__main__":
    main()
