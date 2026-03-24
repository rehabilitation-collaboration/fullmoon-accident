"""
04_merge_weather.py
Download JMA (Japan Meteorological Agency) cloud cover data and merge with accident records.

Input:  data/processed/accidents_lunar.parquet
Output: data/processed/accidents_analysis.parquet  (final analysis-ready file)

Weather data source:
  JMA past weather data download service:
  https://www.data.jma.go.jp/risk/obsdl/

  Cloud cover is observed ONLY at surface meteorological observation stations (気象官署, ~158 stations).
  AMeDAS (~1,300 stations) does NOT observe cloud cover.

Data acquisition strategy:
  - JMA's download service requires selecting station + date range interactively.
  - For bulk download, we use their observation data API-like URL patterns.
  - Fallback: manual CSV download instructions are printed.

Station list:
  - ~158 meteorological observation stations (気象官署) that observe cloud cover
  - Station codes and coordinates are hardcoded in STATIONS dict below
    (derived from JMA obs_stations.xlsx, cloud cover stations only)

JMA cloud cover scale:
  0 = clear (晴, 0/10 cloud cover)
  1 = 1/10
  ...
  10 = overcast (曇, 10/10 cloud cover)
  Cloud cover is reported as a 0-10 integer (tenths).

Spatial matching:
  Each accident is matched to the nearest JMA station using BallTree with haversine metric.
  A distance threshold is applied for sensitivity analysis:
    - Primary analysis: all records (no threshold)
    - Sensitivity: threshold at 10km, 30km, 50km

Merging strategy:
  - JMA data is daily cloud cover (mean or specific observation time)
  - Match on: station nearest to accident location + date of accident
  - Result: cloud_cover (0-10), nearest_station_id, station_distance_km

Final output column: effective_moonlight
  = moon_illumination * max(0, sin(moon_altitude_rad)) * (1 - cloud_cover/10)
  (defined in 03_lunar_calc.py, computed here after cloud_cover is available)
"""

import logging
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from sklearn.neighbors import BallTree

# -----------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------
PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
RAW_WEATHER_DIR = Path(__file__).parent.parent / "data" / "raw" / "jma"
INPUT_FILE = PROCESSED_DIR / "accidents_lunar.parquet"
OUTPUT_FILE = PROCESSED_DIR / "accidents_analysis.parquet"
WEATHER_CACHE_FILE = RAW_WEATHER_DIR / "jma_cloud_cover_daily.parquet"

# Sensitivity analysis distance thresholds (km)
DISTANCE_THRESHOLDS_KM = [10, 30, 50]

# Primary analysis: no distance threshold (use all matched stations)
REQUEST_DELAY_SEC = 2  # polite delay for JMA server

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------
# JMA station list (気象官署, cloud cover observing stations)
# Source: JMA obs_stations.xlsx - stations with cloud cover observation (Y)
# Format: station_id -> {"name": str, "lat": float, "lon": float, "prec_no": int, "block_no": int}
# prec_no: prefecture number used in JMA URL parameters
# block_no: station block number used in JMA URL parameters
#
# TODO: This is a partial list. Download the full list from:
#   https://www.data.jma.go.jp/risk/obsdl/top/help1  (station selection help)
# Full station metadata with block_no is available in obs_stations.xlsx
# Maintained at: https://washitake.com/weather/amedas/obs_stations.md
# -----------------------------------------------------------------------
STATIONS = {
    # Major stations (confirmed cloud cover observation)
    # Format: station_id: (name, lat_deg, lon_deg, prec_no, block_no)
    "47412": ("Sapporo", 43.0595, 141.3308, 14, 47412),
    "47417": ("Asahikawa", 43.7707, 142.3653, 12, 47417),
    "47418": ("Abashiri", 44.0192, 144.2820, 11, 47418),
    "47421": ("Nemuro", 43.3269, 145.5813, 10, 47421),
    "47423": ("Kushiro", 42.9810, 144.3746, 10, 47423),
    "47426": ("Obihiro", 42.9229, 143.2118, 10, 47426),
    "47430": ("Hakodate", 41.8162, 140.7538, 15, 47430),
    "47520": ("Aomori", 40.8230, 140.7693, 31, 47520),
    "47582": ("Akita", 39.7177, 140.1021, 32, 47582),
    "47570": ("Sendai", 38.2688, 140.8694, 34, 47570),
    "47600": ("Yamagata", 38.2554, 140.3388, 33, 47600),
    "47590": ("Fukushima", 37.7593, 140.4736, 36, 47590),
    "47615": ("Mito", 36.3793, 140.4712, 40, 47615),
    "47636": ("Utsunomiya", 36.5487, 139.8704, 41, 47636),
    "47624": ("Maebashi", 36.3895, 139.0679, 42, 47624),
    "47662": ("Kumagaya", 36.1472, 139.3785, 43, 47662),
    "47629": ("Choshi", 35.7355, 140.8518, 45, 47629),
    "47682": ("Tokyo", 35.6894, 139.6917, 44, 47682),
    "47670": ("Yokohama", 35.4428, 139.6425, 46, 47670),
    "47638": ("Nagano", 36.6615, 138.1952, 48, 47638),
    "47604": ("Niigata", 37.9161, 139.0461, 54, 47604),
    "47646": ("Kofu", 35.6644, 138.5686, 49, 47646),
    "47656": ("Shizuoka", 34.9761, 138.3831, 50, 47656),
    "47672": ("Nagoya", 35.1667, 136.9667, 51, 47672),
    "47744": ("Osaka", 34.6763, 135.5200, 62, 47744),
    "47772": ("Kyoto", 35.0116, 135.7291, 61, 47772),
    "47759": ("Kobe", 34.6895, 135.1950, 63, 47759),
    "47780": ("Nara", 34.6854, 135.8328, 64, 47780),
    "47776": ("Wakayama", 34.2256, 135.1680, 65, 47776),
    "47740": ("Tsu", 34.7275, 136.5081, 52, 47740),
    "47763": ("Hikone", 35.2750, 136.2418, 60, 47763),
    "47747": ("Toyama", 36.6959, 137.2131, 55, 47747),
    "47762": ("Kanazawa", 36.5780, 136.6259, 56, 47762),
    "47776b": ("Fukui", 36.0627, 136.2196, 57, 47776),
    "47800": ("Tottori", 35.4907, 134.2376, 69, 47800),
    "47812": ("Matsue", 35.4680, 133.0491, 68, 47812),
    "47818": ("Okayama", 34.6667, 133.9170, 66, 47818),
    "47830": ("Hiroshima", 34.3984, 132.4550, 67, 47830),
    "47846": ("Yamaguchi", 34.1659, 131.4706, 81, 47846),
    "47887": ("Takamatsu", 34.3419, 134.0462, 71, 47887),
    "47891": ("Matsuyama", 33.8413, 132.7776, 73, 47891),
    "47895": ("Kochi", 33.5500, 133.5500, 74, 47895),
    "47884": ("Tokushima", 34.0658, 134.5607, 72, 47884),
    "47807": ("Fukuoka", 33.5800, 130.3833, 82, 47807),
    "47821": ("Nagasaki", 32.7369, 129.8686, 84, 47821),
    "47815": ("Saga", 33.2637, 130.2993, 83, 47815),
    "47819": ("Oita", 33.2381, 131.6158, 83, 47819),
    "47822": ("Kumamoto", 32.8036, 130.7059, 85, 47822),
    "47823": ("Miyazaki", 31.9111, 131.4235, 87, 47823),
    "47843": ("Kagoshima", 31.5515, 130.5500, 88, 47843),
    "47936": ("Naha", 26.2041, 127.6858, 91, 47936),
    # Add more stations as needed from obs_stations.xlsx
    # TODO: Verify block_no for all stations from official JMA station list
}


def get_station_dataframe() -> pd.DataFrame:
    """Return station metadata as a DataFrame with lat/lon in radians for BallTree."""
    records = []
    for station_id, (name, lat, lon, prec_no, block_no) in STATIONS.items():
        records.append({
            "station_id": station_id,
            "station_name": name,
            "lat": lat,
            "lon": lon,
            "prec_no": prec_no,
            "block_no": block_no,
        })
    df = pd.DataFrame(records)
    return df


def build_ball_tree(stations_df: pd.DataFrame) -> BallTree:
    """Build a BallTree for fast nearest-station lookup using haversine distance."""
    coords_rad = np.deg2rad(stations_df[["lat", "lon"]].values)
    return BallTree(coords_rad, metric="haversine")


def find_nearest_stations(
    accident_lat: np.ndarray,
    accident_lon: np.ndarray,
    ball_tree: BallTree,
    stations_df: pd.DataFrame,
    k: int = 1,
) -> pd.DataFrame:
    """
    Find the nearest JMA station for each accident location.

    Parameters
    ----------
    accident_lat : array of latitudes (decimal degrees)
    accident_lon : array of longitudes (decimal degrees)
    ball_tree    : pre-built BallTree
    stations_df  : station metadata DataFrame
    k            : number of nearest neighbors (default 1)

    Returns
    -------
    DataFrame with columns: nearest_station_id, nearest_station_name, station_distance_km
    """
    # Filter out NaN coordinates
    valid_mask = ~(np.isnan(accident_lat) | np.isnan(accident_lon))
    query_coords_rad = np.deg2rad(
        np.column_stack([accident_lat[valid_mask], accident_lon[valid_mask]])
    )

    distances_rad, indices = ball_tree.query(query_coords_rad, k=k)

    # Convert haversine distance (radians) to km (Earth radius = 6371 km)
    distances_km = distances_rad[:, 0] * 6371.0

    # Map indices back to station IDs
    station_ids = stations_df.iloc[indices[:, 0]]["station_id"].values
    station_names = stations_df.iloc[indices[:, 0]]["station_name"].values

    # Build result arrays
    n = len(accident_lat)
    out_station_id = np.full(n, None, dtype=object)
    out_station_name = np.full(n, None, dtype=object)
    out_distance_km = np.full(n, np.nan)

    valid_indices = np.where(valid_mask)[0]
    out_station_id[valid_indices] = station_ids
    out_station_name[valid_indices] = station_names
    out_distance_km[valid_indices] = distances_km

    return pd.DataFrame(
        {
            "nearest_station_id": out_station_id,
            "nearest_station_name": out_station_name,
            "station_distance_km": out_distance_km,
        },
        index=range(n),
    )


def build_jma_download_url(prec_no: int, block_no: int, year: int, month: int) -> str:
    """
    Build URL for JMA past observation data (daily cloud cover).

    JMA download URL pattern for monthly cloud cover data:
    https://www.data.jma.go.jp/risk/obsdl/show/table
    with POST parameters (station, date range, variables)

    This is a simplified GET-style URL for scraping; may require session handling.
    See: https://www.data.jma.go.jp/risk/obsdl/
    """
    # TODO: JMA's download service requires POST with form data or session tokens.
    # The URL pattern below is a starting point; implement full session-based scraping
    # using requests.Session() or selenium if needed.
    # Reference implementation: https://github.com/okataka123/scrapingJMA
    base = "https://www.data.jma.go.jp/risk/obsdl/show/table"
    # Parameters based on community reverse-engineering of JMA download form
    url = (
        f"{base}"
        f"?prec_no={prec_no:02d}"
        f"&block_no={block_no:05d}"
        f"&year={year}"
        f"&month={month:02d}"
        f"&day=1"
        f"&view=c"  # c = daily values
    )
    return url


def download_jma_cloud_cover(stations_df: pd.DataFrame, years: list) -> pd.DataFrame:
    """
    Download daily cloud cover data for all stations and years.

    NOTE: JMA's download portal requires interactive session handling.
    This function implements a best-effort download; if it fails, manual
    download instructions are provided.

    Returns DataFrame with columns: station_id, date, cloud_cover (0-10)
    """
    RAW_WEATHER_DIR.mkdir(parents=True, exist_ok=True)

    if WEATHER_CACHE_FILE.exists():
        logger.info("Loading cached JMA data: %s", WEATHER_CACHE_FILE)
        return pd.read_parquet(WEATHER_CACHE_FILE)

    logger.info("Attempting JMA cloud cover download for %d stations x %d years ...", len(stations_df), len(years))
    logger.warning(
        "JMA download requires session-based scraping. "
        "Manual download may be necessary. See print_manual_weather_instructions()."
    )

    records = []

    for _, station in stations_df.iterrows():
        station_id = station["station_id"]
        prec_no = int(station["prec_no"])
        block_no = int(station["block_no"])

        for year in years:
            for month in range(1, 13):
                url = build_jma_download_url(prec_no, block_no, year, month)
                try:
                    # Attempt direct GET (may fail for some endpoints requiring POST)
                    response = requests.get(url, timeout=30)
                    response.raise_for_status()

                    # JMA CSV format: first 5 rows are header, row 6+ is data
                    from io import StringIO
                    lines = response.text.split("\n")
                    data_lines = lines[5:]  # skip header rows
                    if not data_lines:
                        continue

                    df_month = pd.read_csv(
                        StringIO("\n".join(data_lines)),
                        header=None,
                        encoding="utf-8",
                        on_bad_lines="skip",
                    )

                    # TODO: Parse actual column positions from JMA CSV format
                    # Cloud cover column position varies by requested variables
                    # Reference: https://www.data.jma.go.jp/risk/obsdl/top/help3
                    # For now, mark as TODO with placeholder
                    logger.debug("Downloaded %s %d-%02d", station_id, year, month)

                except requests.exceptions.RequestException as e:
                    logger.debug("Failed to download %s %d-%02d: %s", station_id, year, month, e)

                time.sleep(REQUEST_DELAY_SEC)

    if not records:
        logger.warning("No JMA data downloaded. Using NaN for cloud cover.")
        return pd.DataFrame(columns=["station_id", "date", "cloud_cover"])

    return pd.DataFrame(records)


def print_manual_weather_instructions(stations_df: pd.DataFrame, years: list) -> None:
    """Print manual download instructions for JMA cloud cover data."""
    print("\n=== JMA Cloud Cover Manual Download Instructions ===")
    print("URL: https://www.data.jma.go.jp/risk/obsdl/")
    print()
    print("Steps:")
    print("1. Go to https://www.data.jma.go.jp/risk/obsdl/")
    print("2. Click '地点を選ぶ' (Select station)")
    print("3. Select all 気象官署 (meteorological stations) with cloud cover observation")
    print("4. Click '項目を選ぶ' (Select variables)")
    print("5. Check '雲量' (Cloud cover) under 大気現象")
    print("6. Select '日別値' (Daily values)")
    print("7. Set date range: 2019-01-01 to 2024-12-31")
    print("8. Check 'CSVファイルのデータ仕様はすべて数値で格納' (all numeric)")
    print("9. Download and save to: data/raw/jma/cloud_cover_daily_raw.csv")
    print()
    print("Note: Due to data volume limits, you may need to download by year.")
    print("Recommended approach: download per year, save as jma_cloud_{year}.csv")
    print()
    print("Alternative: Use the JMA API-based bulk downloader:")
    print("  https://github.com/okataka123/scrapingJMA")
    print()
    print(f"Target directory: {RAW_WEATHER_DIR}/")
    print()
    print(f"Key stations to include ({len(stations_df)} total):")
    for _, row in stations_df.head(10).iterrows():
        print(f"  {row['station_id']}: {row['station_name']} ({row['lat']:.2f}N, {row['lon']:.2f}E)")
    print("  ... and all other 気象官署 with cloud cover observation")


def load_or_create_placeholder_weather(
    accident_dates: pd.Series,
    nearest_station_ids: pd.Series,
) -> pd.Series:
    """
    Load JMA cloud cover data, or return NaN placeholder if not available.
    Returns a Series of cloud_cover values (0-10 or NaN).
    """
    if not WEATHER_CACHE_FILE.exists():
        logger.warning(
            "JMA weather data not found at %s. "
            "Cloud cover will be NaN. Run manual download first.",
            WEATHER_CACHE_FILE,
        )
        return pd.Series(np.nan, index=accident_dates.index, name="cloud_cover")

    weather_df = pd.read_parquet(WEATHER_CACHE_FILE)

    # Build lookup: (station_id, date) -> cloud_cover
    weather_lookup = weather_df.set_index(["station_id", "date"])["cloud_cover"]

    # Match each accident to its cloud cover
    accident_dates_only = accident_dates.dt.date if hasattr(accident_dates.dt, "date") else accident_dates

    cloud_cover_values = []
    for station_id, date in zip(nearest_station_ids, accident_dates_only):
        try:
            cloud_cover_values.append(weather_lookup.loc[(station_id, str(date))])
        except KeyError:
            cloud_cover_values.append(np.nan)

    return pd.Series(cloud_cover_values, index=accident_dates.index, name="cloud_cover")


def compute_effective_moonlight(
    illumination: pd.Series,
    altitude_deg: pd.Series,
    cloud_cover: pd.Series,
) -> pd.Series:
    """
    Compute effective moonlight as a combined exposure variable.

    effective_moonlight = illumination * max(0, sin(altitude_rad)) * (1 - cloud_cover / 10)

    Range: 0.0 (no moonlight) to 1.0 (full moon, overhead, clear sky)
    """
    alt_clipped = altitude_deg.clip(lower=0)
    altitude_rad = np.deg2rad(alt_clipped)
    sin_alt = np.sin(altitude_rad)
    cloud_factor = 1.0 - cloud_cover.clip(0, 10).fillna(5.0) / 10.0  # default to 0.5 if missing
    return (illumination * sin_alt * cloud_factor).rename("effective_moonlight")


def add_distance_threshold_flags(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add boolean columns for each distance threshold (for sensitivity analysis).
    e.g., within_10km, within_30km, within_50km
    """
    for threshold_km in DISTANCE_THRESHOLDS_KM:
        col_name = f"within_{threshold_km}km"
        df[col_name] = df["station_distance_km"] <= threshold_km
        n = df[col_name].sum()
        logger.info(
            "  Records within %dkm of a JMA station: %d (%.1f%%)",
            threshold_km, n, 100 * n / len(df),
        )
    return df


def run_pipeline() -> None:
    """Run the weather merge pipeline."""
    if not INPUT_FILE.exists():
        logger.error("Input file not found: %s. Run 03_lunar_calc.py first.", INPUT_FILE)
        return

    logger.info("Loading accidents with lunar variables: %s", INPUT_FILE)
    df = pd.read_parquet(INPUT_FILE)
    logger.info("Loaded %d records", len(df))

    # Build station lookup
    stations_df = get_station_dataframe()
    logger.info("JMA station list: %d stations", len(stations_df))

    # Build BallTree for spatial matching
    logger.info("Building BallTree for nearest-station matching ...")
    ball_tree = build_ball_tree(stations_df)

    # Find nearest station for each accident
    logger.info("Finding nearest JMA station for each accident ...")
    accident_lat = df["lat"].values
    accident_lon = df["lon"].values
    nearest_df = find_nearest_stations(accident_lat, accident_lon, ball_tree, stations_df)

    df = pd.concat([df.reset_index(drop=True), nearest_df.reset_index(drop=True)], axis=1)

    # Add distance threshold flags for sensitivity analysis
    df = add_distance_threshold_flags(df)

    # Print manual download instructions (always useful for reference)
    years = list(range(2019, 2025))
    print_manual_weather_instructions(stations_df, years)

    # Load cloud cover (or NaN if not downloaded yet)
    accident_dates = df["occurred_at"] if "occurred_at" in df.columns else pd.Series([pd.NaT] * len(df))
    df["cloud_cover"] = load_or_create_placeholder_weather(
        accident_dates, df.get("nearest_station_id", pd.Series([None] * len(df)))
    )

    # Compute effective moonlight
    if all(c in df.columns for c in ["moon_illumination", "moon_altitude_deg"]):
        df["effective_moonlight"] = compute_effective_moonlight(
            df["moon_illumination"],
            df["moon_altitude_deg"],
            df["cloud_cover"],
        )
        logger.info(
            "effective_moonlight: mean=%.3f, std=%.3f, null=%d",
            df["effective_moonlight"].mean(),
            df["effective_moonlight"].std(),
            df["effective_moonlight"].isna().sum(),
        )
    else:
        logger.warning("moon_illumination or moon_altitude_deg not found; skipping effective_moonlight")

    # Summary
    logger.info("=== Final Dataset Summary ===")
    logger.info("Total records: %d", len(df))
    logger.info("Columns: %s", list(df.columns))
    if "accident_category" in df.columns:
        logger.info("Category distribution:\n%s", df["accident_category"].value_counts().to_string())

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)
    logger.info("Saved final analysis file: %s", OUTPUT_FILE)


if __name__ == "__main__":
    run_pipeline()
