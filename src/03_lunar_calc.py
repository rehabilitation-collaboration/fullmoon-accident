"""
03_lunar_calc.py
Compute lunar variables for each accident record using PyEphem.

Input:  data/processed/accidents_clean.parquet
Output: data/processed/accidents_lunar.parquet

Variables computed per accident:
  - moon_age_days       : days since last new moon (0-29.5)
  - moon_illumination   : fraction of lunar disk illuminated (0.0-1.0)
  - moon_altitude_rad   : altitude of moon above horizon at accident time/location (radians)
  - moon_altitude_deg   : same in degrees
  - moon_is_up          : boolean, True if moon was above horizon
  - moonrise_utc        : moonrise time (UTC) on accident date at accident location
  - moonset_utc         : moonset time (UTC) on accident date
  - moon_phase_bin      : integer 0-7 (new=0, waxing crescent=1, ..., waning crescent=7)
  - is_full_moon        : boolean, True if moon_illumination >= 0.98 and moon_age_days in [13,16]
  - effective_moonlight : illumination * max(0, sin(altitude)) * (1 - cloud_cover/10)
                          (cloud_cover merged from JMA data in 04_merge_weather.py)

Coordinate handling:
  - NPA accidents have lat/lon in decimal degrees (after conversion in 02_parse_npa.py)
  - PyEphem expects lat/lon as strings in degrees-minutes-seconds or decimal degree strings

Performance note:
  ~1.8M records * PyEphem overhead -> use chunked processing with progress bar.
  On a MacBook M2, expect ~20-30 minutes for full dataset.
  Parallelization via multiprocessing is supported (--workers flag).

PyEphem reference: https://rhodesmill.org/pyephem/
"""

import argparse
import logging
import math
import multiprocessing as mp
from pathlib import Path

import ephem
import numpy as np
import pandas as pd
from tqdm import tqdm

# -----------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------
PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
INPUT_FILE = PROCESSED_DIR / "accidents_clean.parquet"
OUTPUT_FILE = PROCESSED_DIR / "accidents_lunar.parquet"

FULL_MOON_ILLUMINATION_THRESHOLD = 0.98  # fraction (0.0-1.0)
FULL_MOON_AGE_MIN = 13.0  # days since new moon
FULL_MOON_AGE_MAX = 16.0

CHUNK_SIZE = 10_000  # rows per chunk for progress reporting
DEFAULT_WORKERS = max(1, mp.cpu_count() - 1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------
# Moon phase bin labels
# -----------------------------------------------------------------------
# 8-bin lunar phase (matching Onozuka 2018 approach)
# Phase bin is determined by moon_age_days (0-29.53):
#   0: new moon          [0, 3.69)
#   1: waxing crescent   [3.69, 7.38)
#   2: first quarter     [7.38, 11.07)
#   3: waxing gibbous    [11.07, 14.77)
#   4: full moon         [14.77, 18.46)
#   5: waning gibbous    [18.46, 22.15)
#   6: last quarter      [22.15, 25.84)
#   7: waning crescent   [25.84, 29.53)
LUNAR_CYCLE_DAYS = 29.530589
BIN_WIDTH = LUNAR_CYCLE_DAYS / 8  # ~3.69 days per bin

PHASE_BIN_LABELS = [
    "new_moon",
    "waxing_crescent",
    "first_quarter",
    "waxing_gibbous",
    "full_moon",
    "waning_gibbous",
    "last_quarter",
    "waning_crescent",
]


def moon_age_to_phase_bin(moon_age_days: float) -> int:
    """Map moon age (days since new moon) to 0-7 phase bin."""
    return int(moon_age_days / BIN_WIDTH) % 8


# -----------------------------------------------------------------------
# PyEphem computation
# -----------------------------------------------------------------------

def compute_lunar_vars_for_row(
    occurred_at_utc: pd.Timestamp,
    lat_deg: float,
    lon_deg: float,
) -> dict:
    """
    Compute lunar variables for a single accident using PyEphem.

    Parameters
    ----------
    occurred_at_utc : pd.Timestamp (UTC)
    lat_deg : float  decimal degrees north
    lon_deg : float  decimal degrees east

    Returns
    -------
    dict with lunar variable columns (or NaN if inputs are invalid)
    """
    nan_result = {
        "moon_age_days": np.nan,
        "moon_illumination": np.nan,
        "moon_altitude_deg": np.nan,
        "moon_is_up": np.nan,
        "moon_phase_bin": np.nan,
        "moon_phase_label": np.nan,
        "is_full_moon": np.nan,
        "moonrise_utc": pd.NaT,
        "moonset_utc": pd.NaT,
    }

    if pd.isna(occurred_at_utc) or np.isnan(lat_deg) or np.isnan(lon_deg):
        return nan_result

    try:
        # Set up observer
        obs = ephem.Observer()
        obs.lat = str(lat_deg)    # ephem accepts decimal degree strings
        obs.lon = str(lon_deg)
        obs.elevation = 0         # sea level approximation
        obs.date = occurred_at_utc.to_pydatetime()
        obs.pressure = 0          # disable atmospheric refraction for consistency

        moon = ephem.Moon(obs)

        # Moon age: days since last new moon
        prev_new = ephem.previous_new_moon(obs.date)
        moon_age_days = float(obs.date - prev_new)

        # Illumination fraction (0.0-1.0)
        moon_illumination = float(moon.moon_phase)

        # Altitude in degrees (positive = above horizon)
        moon_altitude_deg = float(moon.alt) * 180.0 / math.pi
        moon_is_up = moon_altitude_deg > 0

        # Phase bin (0-7)
        phase_bin = moon_age_to_phase_bin(moon_age_days)
        phase_label = PHASE_BIN_LABELS[phase_bin]

        # Full moon flag
        is_full_moon = (
            moon_illumination >= FULL_MOON_ILLUMINATION_THRESHOLD
            and FULL_MOON_AGE_MIN <= moon_age_days <= FULL_MOON_AGE_MAX
        )

        # Moonrise and moonset (UTC) on the accident date
        # Search within ±12h of the accident time
        try:
            moonrise_utc = pd.Timestamp(obs.previous_rising(moon).datetime())
        except ephem.AlwaysUpError:
            moonrise_utc = pd.NaT
        except ephem.NeverUpError:
            moonrise_utc = pd.NaT

        try:
            moonset_utc = obs.next_setting(moon)
            moonset_utc = pd.Timestamp(moonset_utc.datetime())
        except (ephem.AlwaysUpError, ephem.NeverUpError):
            moonset_utc = pd.NaT

        return {
            "moon_age_days": moon_age_days,
            "moon_illumination": moon_illumination,
            "moon_altitude_deg": moon_altitude_deg,
            "moon_is_up": moon_is_up,
            "moon_phase_bin": phase_bin,
            "moon_phase_label": phase_label,
            "is_full_moon": is_full_moon,
            "moonrise_utc": moonrise_utc,
            "moonset_utc": moonset_utc,
        }

    except Exception as e:
        logger.debug("PyEphem error at %s (%.4f, %.4f): %s", occurred_at_utc, lat_deg, lon_deg, e)
        return nan_result


def process_chunk(chunk: pd.DataFrame) -> pd.DataFrame:
    """Process a chunk of accident records and return lunar variable columns."""
    results = []
    for _, row in chunk.iterrows():
        result = compute_lunar_vars_for_row(
            occurred_at_utc=row["occurred_at"],
            lat_deg=row.get("lat", np.nan),
            lon_deg=row.get("lon", np.nan),
        )
        results.append(result)
    return pd.DataFrame(results, index=chunk.index)


def compute_effective_moonlight(
    illumination: pd.Series,
    altitude_deg: pd.Series,
    cloud_cover: pd.Series,
) -> pd.Series:
    """
    Compute effective moonlight as a combined exposure variable.

    Formula:
      effective_moonlight = illumination * max(0, sin(altitude_rad)) * (1 - cloud_cover / 10)

    Where cloud_cover is on the 0-10 scale used by JMA (気象庁 雲量).
    This variable is added in 04_merge_weather.py after joining JMA data.

    Parameters
    ----------
    illumination  : fraction 0.0-1.0
    altitude_deg  : degrees (-90 to 90)
    cloud_cover   : JMA cloud cover 0-10 (0=clear, 10=overcast)

    Returns
    -------
    pd.Series of effective moonlight values (0.0-1.0)
    """
    altitude_rad = np.deg2rad(altitude_deg.clip(lower=0))  # below horizon -> 0
    sin_alt = np.sin(altitude_rad)
    cloud_factor = 1.0 - cloud_cover.clip(0, 10) / 10.0
    return illumination * sin_alt * cloud_factor


def run_pipeline(workers: int = 1) -> None:
    """Run the lunar calculation pipeline."""
    if not INPUT_FILE.exists():
        logger.error("Input file not found: %s. Run 02_parse_npa.py first.", INPUT_FILE)
        return

    logger.info("Loading accidents data: %s", INPUT_FILE)
    df = pd.read_parquet(INPUT_FILE)
    logger.info("Loaded %d records", len(df))

    # Ensure occurred_at is UTC-aware or naive (NPA records are Japan Standard Time JST=UTC+9)
    # Convert JST to UTC for PyEphem (which uses UTC)
    if "occurred_at" in df.columns:
        if df["occurred_at"].dt.tz is None:
            logger.info("Converting occurred_at from JST (UTC+9) to UTC ...")
            df["occurred_at"] = pd.to_datetime(df["occurred_at"]).dt.tz_localize(
                "Asia/Tokyo"
            ).dt.tz_convert("UTC")
    else:
        logger.error("Column 'occurred_at' not found. Check 02_parse_npa.py output.")
        return

    logger.info("Computing lunar variables for %d records ...", len(df))
    logger.info("(This may take 20-30 minutes on a laptop)")

    chunks = [df[i:i + CHUNK_SIZE] for i in range(0, len(df), CHUNK_SIZE)]
    logger.info("Processing %d chunks of %d rows each", len(chunks), CHUNK_SIZE)

    if workers > 1:
        logger.info("Using %d parallel workers", workers)
        with mp.Pool(workers) as pool:
            chunk_results = list(tqdm(pool.imap(process_chunk, chunks), total=len(chunks)))
    else:
        chunk_results = []
        for chunk in tqdm(chunks, desc="Lunar calc"):
            chunk_results.append(process_chunk(chunk))

    lunar_df = pd.concat(chunk_results)

    # Join lunar variables back to the main dataframe
    df_out = df.join(lunar_df)

    # Log summary statistics
    logger.info("=== Lunar Variables Summary ===")
    if "moon_illumination" in df_out.columns:
        logger.info(
            "moon_illumination: mean=%.3f, std=%.3f",
            df_out["moon_illumination"].mean(),
            df_out["moon_illumination"].std(),
        )
    if "is_full_moon" in df_out.columns:
        n_full = df_out["is_full_moon"].sum()
        logger.info("Full moon accidents: %d (%.1f%%)", n_full, 100 * n_full / len(df_out))
    if "moon_phase_label" in df_out.columns:
        logger.info(
            "Phase distribution:\n%s",
            df_out["moon_phase_label"].value_counts().sort_index().to_string(),
        )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df_out.to_parquet(OUTPUT_FILE, index=False)
    logger.info("Saved: %s", OUTPUT_FILE)


def main() -> None:
    global INPUT_FILE

    parser = argparse.ArgumentParser(description="Compute lunar variables for accident records")
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help=f"Number of parallel workers (default: 1, max: {DEFAULT_WORKERS})",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=None,
        help="Process only N records (for testing)",
    )
    args = parser.parse_args()

    if args.sample:
        logger.info("SAMPLE MODE: processing only %d records", args.sample)
        sample_file = INPUT_FILE.parent / "accidents_clean_sample.parquet"
        df = pd.read_parquet(INPUT_FILE).head(args.sample)
        df.to_parquet(sample_file, index=False)
        INPUT_FILE = sample_file

    run_pipeline(workers=args.workers)


if __name__ == "__main__":
    main()
