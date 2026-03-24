"""
05_eda.py
Exploratory Data Analysis for Full Moon x Traffic Accidents.

Input:  data/processed/accidents_analysis.parquet
Output: output/eda_*.png figures + console summary statistics

Key analyses:
  1. Descriptive statistics table
  2. Accident count by moon phase (8-bin) stratified by accident type
  3. Nighttime-only analysis (where moonlight matters)
  4. Onozuka 2018 replication check (overall full moon vs non-full moon)
  5. Day-of-week and seasonal confounders
"""

import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
OUTPUT_DIR = Path(__file__).parent.parent / "output"
INPUT_FILE = PROCESSED_DIR / "accidents_analysis.parquet"

PHASE_ORDER = [
    "new_moon", "waxing_crescent", "first_quarter", "waxing_gibbous",
    "full_moon", "waning_gibbous", "last_quarter", "waning_crescent",
]
PHASE_LABELS = [
    "New", "Wax.Cr", "1st Q", "Wax.Gi",
    "Full", "Wan.Gi", "3rd Q", "Wan.Cr",
]
CATEGORY_ORDER = ["pedestrian", "bicycle", "motorcycle", "car_car", "single"]
CATEGORY_LABELS = ["Pedestrian", "Bicycle", "Motorcycle", "Car-Car", "Single"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

sns.set_theme(style="whitegrid", font_scale=1.1)
plt.rcParams["figure.dpi"] = 150


def load_data() -> pd.DataFrame:
    logger.info("Loading: %s", INPUT_FILE)
    df = pd.read_parquet(INPUT_FILE)
    logger.info("Loaded %d records", len(df))
    return df


def descriptive_stats(df: pd.DataFrame) -> None:
    """Print descriptive statistics table."""
    logger.info("=== Descriptive Statistics ===")

    # By year
    print("\n--- Records by Year ---")
    print(df["data_year"].value_counts().sort_index().to_string())

    # By accident category
    print("\n--- Records by Accident Category ---")
    print(df["accident_category"].value_counts().to_string())

    # By day/night
    print("\n--- Records by Day/Night ---")
    print(df["daynight"].value_counts().to_string())

    # By weather
    print("\n--- Records by Weather ---")
    print(df["weather"].value_counts().to_string())

    # Nighttime subset
    night = df[df["daynight"].isin(["night", "night_dark", "dusk"])]
    print(f"\n--- Nighttime records: {len(night)} ({100*len(night)/len(df):.1f}%) ---")
    print(night["accident_category"].value_counts().to_string())

    # Moon phase distribution
    print("\n--- Moon Phase Distribution ---")
    print(df["moon_phase_label"].value_counts().reindex(PHASE_ORDER).to_string())

    # Full moon records
    n_full = df["is_full_moon"].sum()
    print(f"\n--- Full Moon (illumination>=0.98): {n_full} ({100*n_full/len(df):.1f}%) ---")


def plot_accidents_by_phase_and_type(df: pd.DataFrame) -> None:
    """
    Core figure: accident count per day by moon phase, stratified by accident type.
    This tests the central hypothesis: pedestrian ↓ vs car-car ↑ on full moon.
    """
    # Count accidents per date
    df_date = df.copy()
    df_date["date"] = df_date["occurred_at"].dt.date

    # Daily counts by category and phase
    daily = (
        df_date.groupby(["date", "moon_phase_label", "accident_category"])
        .size()
        .reset_index(name="count")
    )

    # Mean daily count by phase and category
    mean_daily = (
        daily.groupby(["moon_phase_label", "accident_category"])["count"]
        .mean()
        .reset_index()
    )

    fig, axes = plt.subplots(2, 3, figsize=(16, 10), sharey=False)
    axes = axes.flatten()

    for i, (cat, label) in enumerate(zip(CATEGORY_ORDER, CATEGORY_LABELS)):
        ax = axes[i]
        subset = mean_daily[mean_daily["accident_category"] == cat]
        subset = subset.set_index("moon_phase_label").reindex(PHASE_ORDER)

        bars = ax.bar(range(8), subset["count"], color=sns.color_palette("deep")[i])
        ax.set_xticks(range(8))
        ax.set_xticklabels(PHASE_LABELS, rotation=45, ha="right", fontsize=9)
        ax.set_title(label, fontweight="bold")
        ax.set_ylabel("Mean daily count")

        # Add overall mean line
        overall_mean = subset["count"].mean()
        ax.axhline(overall_mean, color="red", linestyle="--", alpha=0.7, linewidth=1)

        # Annotate full moon value vs mean
        full_val = subset.loc["full_moon", "count"]
        pct_diff = (full_val - overall_mean) / overall_mean * 100
        ax.annotate(
            f"{pct_diff:+.2f}%",
            xy=(4, full_val),
            xytext=(4, full_val + overall_mean * 0.02),
            ha="center",
            fontsize=10,
            fontweight="bold",
            color="darkred",
        )

    # Hide unused subplot
    axes[5].set_visible(False)

    fig.suptitle(
        "Mean Daily Accident Count by Moon Phase and Accident Type\n(All hours, 2019-2024)",
        fontsize=14, fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_phase_by_type_all.png", bbox_inches="tight")
    logger.info("Saved: eda_phase_by_type_all.png")
    plt.close(fig)


def plot_accidents_by_phase_nighttime(df: pd.DataFrame) -> None:
    """Same as above but restricted to nighttime-only (where moonlight matters)."""
    night = df[df["daynight"].isin(["night", "night_dark", "dusk"])].copy()
    night["date"] = night["occurred_at"].dt.date

    daily = (
        night.groupby(["date", "moon_phase_label", "accident_category"])
        .size()
        .reset_index(name="count")
    )
    mean_daily = (
        daily.groupby(["moon_phase_label", "accident_category"])["count"]
        .mean()
        .reset_index()
    )

    fig, axes = plt.subplots(2, 3, figsize=(16, 10), sharey=False)
    axes = axes.flatten()

    for i, (cat, label) in enumerate(zip(CATEGORY_ORDER, CATEGORY_LABELS)):
        ax = axes[i]
        subset = mean_daily[mean_daily["accident_category"] == cat]
        subset = subset.set_index("moon_phase_label").reindex(PHASE_ORDER)

        bars = ax.bar(range(8), subset["count"], color=sns.color_palette("Set2")[i])
        ax.set_xticks(range(8))
        ax.set_xticklabels(PHASE_LABELS, rotation=45, ha="right", fontsize=9)
        ax.set_title(label, fontweight="bold")
        ax.set_ylabel("Mean daily count")

        overall_mean = subset["count"].mean()
        ax.axhline(overall_mean, color="red", linestyle="--", alpha=0.7, linewidth=1)

        full_val = subset.loc["full_moon", "count"]
        pct_diff = (full_val - overall_mean) / overall_mean * 100
        ax.annotate(
            f"{pct_diff:+.2f}%",
            xy=(4, full_val),
            xytext=(4, full_val + overall_mean * 0.02),
            ha="center",
            fontsize=10,
            fontweight="bold",
            color="darkred",
        )

    axes[5].set_visible(False)

    fig.suptitle(
        "Mean Daily Accident Count by Moon Phase and Accident Type\n(NIGHTTIME ONLY: dusk + night, 2019-2024)",
        fontsize=14, fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_phase_by_type_night.png", bbox_inches="tight")
    logger.info("Saved: eda_phase_by_type_night.png")
    plt.close(fig)


def plot_onozuka_replication(df: pd.DataFrame) -> None:
    """
    Replicate Onozuka 2018: compare total accident count on full moon vs non-full moon nights.
    Use 8-bin phase categorization for comparison.
    """
    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night["date"] = night["occurred_at"].dt.date

    daily_total = night.groupby(["date", "moon_phase_label"]).size().reset_index(name="count")
    phase_means = daily_total.groupby("moon_phase_label")["count"].agg(["mean", "std", "count"])
    phase_means = phase_means.reindex(PHASE_ORDER)

    print("\n=== Onozuka Replication: Nighttime Daily Accident Counts by Phase ===")
    print(phase_means.to_string())

    full_mean = phase_means.loc["full_moon", "mean"]
    new_mean = phase_means.loc["new_moon", "mean"]
    overall_mean = phase_means["mean"].mean()
    print(f"\nFull moon mean: {full_mean:.2f}")
    print(f"New moon mean:  {new_mean:.2f}")
    print(f"Overall mean:   {overall_mean:.2f}")
    print(f"Full/New ratio: {full_mean/new_mean:.4f}")
    print(f"Full/Overall:   {full_mean/overall_mean:.4f}")

    # Simple bar chart
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["gold" if p == "full_moon" else "steelblue" for p in PHASE_ORDER]
    ax.bar(range(8), phase_means["mean"], color=colors, edgecolor="gray")
    ax.errorbar(
        range(8), phase_means["mean"],
        yerr=phase_means["std"] / np.sqrt(phase_means["count"]),
        fmt="none", color="black", capsize=3,
    )
    ax.set_xticks(range(8))
    ax.set_xticklabels(PHASE_LABELS, rotation=45, ha="right")
    ax.set_ylabel("Mean daily nighttime accidents")
    ax.set_title("Onozuka Replication: Nighttime Accidents by Moon Phase\n(night only, all types, 2019-2024)")
    ax.axhline(overall_mean, color="red", linestyle="--", alpha=0.5)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_onozuka_replication.png", bbox_inches="tight")
    logger.info("Saved: eda_onozuka_replication.png")
    plt.close(fig)


def plot_confounders(df: pd.DataFrame) -> None:
    """Check weekday, seasonal, and yearly patterns as confounders."""
    df_c = df.copy()
    df_c["date"] = df_c["occurred_at"].dt.date
    df_c["month"] = df_c["occurred_at"].dt.month
    df_c["dow"] = df_c["occurred_at"].dt.dayofweek  # 0=Mon, 6=Sun

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # Day of week
    dow_counts = df_c.groupby("dow").size()
    axes[0].bar(range(7), dow_counts.values, color="steelblue")
    axes[0].set_xticks(range(7))
    axes[0].set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    axes[0].set_title("Accidents by Day of Week")
    axes[0].set_ylabel("Total count (6 years)")

    # Month
    month_counts = df_c.groupby("month").size()
    axes[1].bar(range(1, 13), month_counts.values, color="coral")
    axes[1].set_xticks(range(1, 13))
    axes[1].set_title("Accidents by Month")

    # Year
    year_counts = df_c.groupby("data_year").size()
    axes[2].bar(year_counts.index, year_counts.values, color="seagreen")
    axes[2].set_title("Accidents by Year")

    fig.suptitle("Confounder Check: Temporal Patterns", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_confounders.png", bbox_inches="tight")
    logger.info("Saved: eda_confounders.png")
    plt.close(fig)


def plot_illumination_dose_response(df: pd.DataFrame) -> None:
    """
    Dose-response: accident rate vs moon illumination (continuous).
    Nighttime only, stratified by accident type.
    """
    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night["illum_bin"] = pd.cut(night["moon_illumination"], bins=10)

    fig, ax = plt.subplots(figsize=(12, 7))

    for i, (cat, label) in enumerate(zip(CATEGORY_ORDER, CATEGORY_LABELS)):
        subset = night[night["accident_category"] == cat]
        # Group by illumination bin, count per bin / number of dates in bin
        binned = subset.groupby("illum_bin", observed=True).size()
        # Normalize by number of dates in each bin (approximate)
        date_counts = night.groupby("illum_bin", observed=True)["occurred_at"].apply(
            lambda x: x.dt.date.nunique()
        )
        rate = binned / date_counts
        midpoints = [interval.mid for interval in rate.index]
        ax.plot(midpoints, rate, marker="o", label=label, linewidth=2)

    ax.set_xlabel("Moon Illumination Fraction")
    ax.set_ylabel("Accidents per nighttime date")
    ax.set_title("Dose-Response: Nighttime Accident Rate vs Moon Illumination\nby Accident Type (2019-2024)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_dose_response.png", bbox_inches="tight")
    logger.info("Saved: eda_dose_response.png")
    plt.close(fig)


def plot_clear_vs_cloudy_night(df: pd.DataFrame) -> None:
    """
    Key analysis: Compare moon phase effect on clear nights vs cloudy nights.
    Tyndall 2025 found pedestrian fatalities DOWN 17% on clear full moon nights.
    Cloud cover threshold: JMA cloud_cover_jma <= 5 = "clear", > 5 = "cloudy".
    """
    if "cloud_cover_jma" not in df.columns:
        logger.warning("cloud_cover_jma not found, skipping clear vs cloudy analysis")
        return

    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night["date"] = night["occurred_at"].dt.date
    night["sky"] = np.where(night["cloud_cover_jma"] <= 5, "Clear (≤5)", "Cloudy (>5)")

    fig, axes = plt.subplots(2, 3, figsize=(18, 11), sharey=False)
    axes = axes.flatten()

    for i, (cat, label) in enumerate(zip(CATEGORY_ORDER, CATEGORY_LABELS)):
        ax = axes[i]
        subset = night[night["accident_category"] == cat]

        for sky_label, color, marker in [("Clear (≤5)", "darkorange", "o"),
                                          ("Cloudy (>5)", "steelblue", "s")]:
            sky_sub = subset[subset["sky"] == sky_label]
            daily = (
                sky_sub.groupby(["date", "moon_phase_label"])
                .size()
                .reset_index(name="count")
            )
            mean_daily = (
                daily.groupby("moon_phase_label")["count"]
                .mean()
                .reindex(PHASE_ORDER)
            )
            ax.plot(range(8), mean_daily.values, marker=marker, label=sky_label,
                    color=color, linewidth=2)

        ax.set_xticks(range(8))
        ax.set_xticklabels(PHASE_LABELS, rotation=45, ha="right", fontsize=9)
        ax.set_title(label, fontweight="bold")
        ax.set_ylabel("Mean daily count")
        if i == 0:
            ax.legend(fontsize=9)

    axes[5].set_visible(False)
    fig.suptitle(
        "Moon Phase Effect: Clear vs Cloudy Nights\n"
        "(Nighttime only, JMA cloud cover ≤5 vs >5, 2019-2024)",
        fontsize=14, fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_clear_vs_cloudy.png", bbox_inches="tight")
    logger.info("Saved: eda_clear_vs_cloudy.png")
    plt.close(fig)

    # Print summary statistics
    print("\n=== Clear vs Cloudy Night: Full Moon Effect ===")
    for cat, label in zip(CATEGORY_ORDER, CATEGORY_LABELS):
        subset = night[night["accident_category"] == cat]
        for sky in ["Clear (≤5)", "Cloudy (>5)"]:
            sky_sub = subset[subset["sky"] == sky]
            full = sky_sub[sky_sub["moon_phase_label"] == "full_moon"]
            non_full = sky_sub[sky_sub["moon_phase_label"] != "full_moon"]
            n_dates_full = full["date"].nunique()
            n_dates_non = non_full["date"].nunique()
            rate_full = len(full) / max(n_dates_full, 1)
            rate_non = len(non_full) / max(n_dates_non, 1)
            pct = (rate_full - rate_non) / rate_non * 100 if rate_non > 0 else 0
            print(f"  {label:12s} {sky:14s}: Full={rate_full:.2f}/day, "
                  f"Non-full={rate_non:.2f}/day, diff={pct:+.2f}%")


def plot_effective_moonlight_dose(df: pd.DataFrame) -> None:
    """
    Dose-response using effective_moonlight (illumination * sin(alt) * cloud_factor).
    This is the novel continuous exposure variable.
    """
    night = df[df["daynight"].isin(["night", "night_dark"])].copy()
    night = night[night["effective_moonlight"].notna()].copy()
    night["eml_bin"] = pd.cut(night["effective_moonlight"], bins=10)

    fig, ax = plt.subplots(figsize=(12, 7))

    for i, (cat, label) in enumerate(zip(CATEGORY_ORDER, CATEGORY_LABELS)):
        subset = night[night["accident_category"] == cat]
        binned = subset.groupby("eml_bin", observed=True).size()
        date_counts = night.groupby("eml_bin", observed=True)["occurred_at"].apply(
            lambda x: x.dt.date.nunique()
        )
        rate = binned / date_counts
        midpoints = [interval.mid for interval in rate.index]
        ax.plot(midpoints, rate, marker="o", label=label, linewidth=2)

    ax.set_xlabel("Effective Moonlight (illumination × sin(alt) × cloud factor)")
    ax.set_ylabel("Accidents per nighttime date")
    ax.set_title(
        "Dose-Response: Nighttime Accident Rate vs Effective Moonlight\n"
        "by Accident Type (2019-2024, JMA cloud cover adjusted)"
    )
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "eda_effective_moonlight_dose.png", bbox_inches="tight")
    logger.info("Saved: eda_effective_moonlight_dose.png")
    plt.close(fig)


def cloud_cover_summary(df: pd.DataFrame) -> None:
    """Print cloud cover data quality summary."""
    if "cloud_cover_jma" not in df.columns:
        return

    print("\n=== Cloud Cover Data Summary ===")
    jma = df["cloud_cover_jma"]
    print(f"  JMA cloud cover: N={jma.notna().sum()}, "
          f"mean={jma.mean():.2f}, std={jma.std():.2f}, "
          f"null={jma.isna().sum()} ({100*jma.isna().mean():.1f}%)")

    if "cloud_cover_est" in df.columns:
        est = df["cloud_cover_est"]
        both = df[jma.notna() & est.notna()]
        corr = both["cloud_cover_jma"].corr(both["cloud_cover_est"])
        print(f"  NPA estimate: mean={est.mean():.2f}")
        print(f"  JMA-NPA correlation: r={corr:.3f} (on {len(both)} records)")

    # Night-only effective moonlight stats
    night = df[df["daynight"].isin(["night", "night_dark"])]
    eml = night["effective_moonlight"]
    print(f"\n  Effective moonlight (night): mean={eml.mean():.4f}, "
          f"std={eml.std():.4f}, max={eml.max():.4f}")
    print(f"  EML > 0: {(eml > 0).sum()} ({100*(eml > 0).mean():.1f}%)")
    print(f"  EML > 0.1: {(eml > 0.1).sum()} ({100*(eml > 0.1).mean():.1f}%)")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data()

    descriptive_stats(df)
    cloud_cover_summary(df)
    plot_accidents_by_phase_and_type(df)
    plot_accidents_by_phase_nighttime(df)
    plot_onozuka_replication(df)
    plot_confounders(df)
    plot_illumination_dose_response(df)
    plot_clear_vs_cloudy_night(df)
    plot_effective_moonlight_dose(df)

    logger.info("EDA complete. Figures saved to %s", OUTPUT_DIR)


if __name__ == "__main__":
    main()
