"""
07_integrate_cloud.py
Integrate JMA scraped cloud cover data into accidents_analysis.parquet.

Problem: 04_merge_weather.py and 06_scrape_jma_cloud.py use different station IDs
(e.g., Asahikawa = "47417" in 04 vs "47407" in 06). This script bridges the gap by:
  1. Loading per-station cloud cover parquets from the scraper
  2. Building a BallTree from the 50 scraper stations (with hardcoded coordinates)
  3. Matching each accident to the nearest scraper station
  4. Looking up cloud cover for (station, date)
  5. Recomputing effective_moonlight with actual cloud cover
  6. Saving updated accidents_analysis.parquet

Input:  data/processed/accidents_analysis.parquet (from 04)
        data/raw/jma/cloud_*.parquet (from 06)
Output: data/processed/accidents_analysis.parquet (updated with JMA cloud cover)
"""

import logging
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
RAW_JMA_DIR = Path(__file__).parent.parent / "data" / "raw" / "jma"
INPUT_FILE = PROCESSED_DIR / "accidents_analysis.parquet"
OUTPUT_FILE = PROCESSED_DIR / "accidents_analysis.parquet"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# 50 scraper stations with coordinates (lat, lon in decimal degrees)
# station_id matches 06_scrape_jma_cloud.py STATIONS block_no
SCRAPER_STATIONS = {
    "47412": ("Sapporo", 43.0621, 141.3544),
    "47407": ("Asahikawa", 43.7558, 142.3728),
    "47409": ("Abashiri", 44.0178, 144.2731),
    "47418": ("Kushiro", 42.9849, 144.3814),
    "47430": ("Hakodate", 41.8168, 140.7531),
    "47575": ("Aomori", 40.8244, 140.7681),
    "47582": ("Akita", 39.7168, 140.1003),
    "47584": ("Morioka", 39.6947, 141.1647),
    "47590": ("Sendai", 38.2614, 140.8972),
    "47588": ("Yamagata", 38.2553, 140.3397),
    "47595": ("Fukushima", 37.7583, 140.4700),
    "47629": ("Mito", 36.3800, 140.4672),
    "47615": ("Utsunomiya", 36.5489, 139.8697),
    "47624": ("Maebashi", 36.3906, 139.0603),
    "47626": ("Kumagaya", 36.1500, 139.3833),
    "47682": ("Chiba", 35.6072, 140.1031),
    "47662": ("Tokyo", 35.6917, 139.7500),
    "47670": ("Yokohama", 35.4381, 139.6536),
    "47610": ("Nagano", 36.6614, 138.1947),
    "47604": ("Niigata", 37.9178, 139.0392),
    "47638": ("Kofu", 35.6631, 138.5678),
    "47656": ("Shizuoka", 34.9750, 138.4031),
    "47636": ("Nagoya", 35.1667, 136.9650),
    "47607": ("Toyama", 36.7075, 137.2017),
    "47605": ("Kanazawa", 36.5883, 136.6322),
    "47616": ("Fukui", 36.0567, 136.2214),
    "47651": ("Tsu", 34.7272, 136.5078),
    "47761": ("Hikone", 35.2756, 136.2444),
    "47759": ("Kyoto", 35.0119, 135.7336),
    "47772": ("Osaka", 34.6819, 135.5183),
    "47770": ("Kobe", 34.6942, 135.2100),
    "47780": ("Nara", 34.6850, 135.8283),
    "47777": ("Wakayama", 34.2264, 135.1647),
    "47746": ("Tottori", 35.4872, 134.2383),
    "47741": ("Matsue", 35.4575, 133.0647),
    "47768": ("Okayama", 34.6617, 133.9147),
    "47765": ("Hiroshima", 34.3978, 132.4597),
    "47784": ("Yamaguchi", 34.1744, 131.4722),
    "47891": ("Takamatsu", 34.3167, 134.0500),
    "47887": ("Matsuyama", 33.8417, 132.7756),
    "47893": ("Kochi", 33.5500, 133.5472),
    "47895": ("Tokushima", 34.0667, 134.5506),
    "47807": ("Fukuoka", 33.5817, 130.3756),
    "47813": ("Saga", 33.2647, 130.3050),
    "47817": ("Nagasaki", 32.7325, 129.8706),
    "47819": ("Kumamoto", 32.8122, 130.7069),
    "47815": ("Oita", 33.2364, 131.6178),
    "47830": ("Miyazaki", 31.9383, 131.4139),
    "47827": ("Kagoshima", 31.5533, 130.5467),
    "47936": ("Naha", 26.2067, 127.6908),
}


def load_cloud_data() -> pd.DataFrame:
    """Load all per-station cloud cover parquet files from the scraper."""
    cloud_files = sorted(RAW_JMA_DIR.glob("cloud_*.parquet"))
    if not cloud_files:
        logger.error("No cloud cover files found in %s", RAW_JMA_DIR)
        return pd.DataFrame()

    dfs = []
    for f in cloud_files:
        df = pd.read_parquet(f)
        dfs.append(df)
        logger.info("  Loaded %s: %d records", f.name, len(df))

    cloud_df = pd.concat(dfs, ignore_index=True)
    logger.info("Total cloud records: %d from %d stations", len(cloud_df), len(cloud_files))
    return cloud_df


def build_scraper_balltree():
    """Build BallTree from the 50 scraper stations."""
    records = []
    for sid, (name, lat, lon) in SCRAPER_STATIONS.items():
        records.append({"station_id": sid, "name": name, "lat": lat, "lon": lon})
    stations_df = pd.DataFrame(records)

    coords_rad = np.deg2rad(stations_df[["lat", "lon"]].values)
    tree = BallTree(coords_rad, metric="haversine")
    return tree, stations_df


def match_accidents_to_cloud_stations(df: pd.DataFrame, tree: BallTree,
                                       stations_df: pd.DataFrame) -> pd.DataFrame:
    """Match each accident to nearest scraper station. Returns cloud_station_id + distance."""
    lat = df["lat"].values
    lon = df["lon"].values
    valid = ~(np.isnan(lat) | np.isnan(lon))

    query_rad = np.deg2rad(np.column_stack([lat[valid], lon[valid]]))
    dist_rad, idx = tree.query(query_rad, k=1)
    dist_km = dist_rad[:, 0] * 6371.0

    n = len(df)
    cloud_sid = np.full(n, None, dtype=object)
    cloud_dist = np.full(n, np.nan)

    valid_idx = np.where(valid)[0]
    cloud_sid[valid_idx] = stations_df.iloc[idx[:, 0]]["station_id"].values
    cloud_dist[valid_idx] = dist_km

    df["cloud_station_id"] = cloud_sid
    df["cloud_station_distance_km"] = cloud_dist
    return df


def merge_cloud_cover(df: pd.DataFrame, cloud_df: pd.DataFrame) -> pd.DataFrame:
    """Merge cloud cover values into accident records by (station_id, date)."""
    # Prepare cloud lookup table with string date key
    cloud_lookup = cloud_df[["station_id", "date", "cloud_cover"]].copy()
    cloud_lookup["date_str"] = cloud_lookup["date"].astype(str).str[:10]
    cloud_lookup = cloud_lookup.drop_duplicates(subset=["station_id", "date_str"])

    # Prepare accident merge keys
    df["_date_str"] = df["occurred_at"].dt.strftime("%Y-%m-%d")

    # Merge using pandas (vectorized, fast)
    merged = df.merge(
        cloud_lookup[["station_id", "date_str", "cloud_cover"]].rename(
            columns={"station_id": "cloud_station_id", "date_str": "_date_str",
                     "cloud_cover": "cloud_cover_jma"}
        ),
        on=["cloud_station_id", "_date_str"],
        how="left",
    )
    df["cloud_cover_jma"] = merged["cloud_cover_jma"].values
    df.drop(columns=["_date_str"], inplace=True)
    return df


def compute_effective_moonlight(df: pd.DataFrame) -> pd.DataFrame:
    """Recompute effective_moonlight with JMA cloud cover."""
    cloud = df["cloud_cover_jma"].copy()
    # Fall back to NPA estimate where JMA is missing
    cloud = cloud.fillna(df.get("cloud_cover_est", pd.Series(5.0, index=df.index)))

    alt_clipped = df["moon_altitude_deg"].clip(lower=0)
    alt_rad = np.deg2rad(alt_clipped)
    sin_alt = np.sin(alt_rad)
    cloud_factor = 1.0 - cloud.clip(0, 10) / 10.0

    df["effective_moonlight"] = df["moon_illumination"] * sin_alt * cloud_factor
    return df


def main():
    if not INPUT_FILE.exists():
        logger.error("Input not found: %s", INPUT_FILE)
        return

    logger.info("Loading accidents: %s", INPUT_FILE)
    df = pd.read_parquet(INPUT_FILE)
    logger.info("Loaded %d records", len(df))

    # Load cloud cover data
    logger.info("Loading JMA cloud cover data ...")
    cloud_df = load_cloud_data()
    if cloud_df.empty:
        logger.error("No cloud cover data. Run 06_scrape_jma_cloud.py first.")
        return

    # Build BallTree from scraper stations
    logger.info("Building BallTree from %d scraper stations ...", len(SCRAPER_STATIONS))
    tree, stations_df = build_scraper_balltree()

    # Match accidents to nearest cloud station
    logger.info("Matching accidents to nearest cloud station ...")
    df = match_accidents_to_cloud_stations(df, tree, stations_df)

    dist_stats = df["cloud_station_distance_km"].describe()
    logger.info("Cloud station distance: mean=%.1fkm, max=%.1fkm", dist_stats["mean"], dist_stats["max"])

    # Merge cloud cover
    logger.info("Merging cloud cover values ...")
    df = merge_cloud_cover(df, cloud_df)

    n_matched = df["cloud_cover_jma"].notna().sum()
    logger.info("Cloud cover matched: %d/%d (%.1f%%)", n_matched, len(df), 100 * n_matched / len(df))
    logger.info("Cloud cover JMA stats: mean=%.2f, std=%.2f",
                df["cloud_cover_jma"].mean(), df["cloud_cover_jma"].std())

    # Recompute effective moonlight
    logger.info("Recomputing effective_moonlight with JMA cloud cover ...")
    df = compute_effective_moonlight(df)
    logger.info("effective_moonlight: mean=%.4f, std=%.4f, null=%d",
                df["effective_moonlight"].mean(), df["effective_moonlight"].std(),
                df["effective_moonlight"].isna().sum())

    # Save
    df.to_parquet(OUTPUT_FILE, index=False)
    logger.info("Saved: %s (%d records, %d columns)", OUTPUT_FILE, len(df), len(df.columns))


if __name__ == "__main__":
    main()
