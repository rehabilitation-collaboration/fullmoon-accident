"""
06_scrape_jma_cloud.py
Scrape JMA daily weather summary to estimate cloud cover.

Strategy: Use daily_s1.php (surface station daily data), which has
天気概況 (weather summary) for daytime and nighttime. This gives us
one page per station per month (31 rows), vastly more efficient than
hourly scraping.

天気概況 to cloud cover mapping:
  快晴 -> 0.5 (almost clear)
  晴   -> 5.0 (midpoint of 2-8)
  薄曇 -> 6.5
  曇   -> 9.5 (midpoint of 9-10)
  雨/雪/雷雨/みぞれ/霧 -> 9.5 (overcast)

Modifiers: "一時" (briefly), "時々" (sometimes), "後" (then) adjust the estimate.

50 stations x 72 months = 3,600 requests at 0.5s each = ~30 minutes.
"""

import argparse
import logging
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

RAW_DIR = Path(__file__).parent.parent / "data" / "raw" / "jma"
CACHE_FILE = RAW_DIR / "jma_cloud_cover_daily.parquet"

STATIONS = [
    ("47412", 14, "Sapporo"),
    ("47407", 12, "Asahikawa"),
    ("47409", 17, "Abashiri"),
    ("47418", 19, "Kushiro"),
    ("47430", 23, "Hakodate"),
    ("47575", 31, "Aomori"),
    ("47582", 32, "Akita"),
    ("47584", 33, "Morioka"),
    ("47590", 34, "Sendai"),
    ("47588", 35, "Yamagata"),
    ("47595", 36, "Fukushima"),
    ("47629", 40, "Mito"),
    ("47615", 41, "Utsunomiya"),
    ("47624", 42, "Maebashi"),
    ("47626", 43, "Kumagaya"),
    ("47682", 45, "Chiba"),
    ("47662", 44, "Tokyo"),
    ("47670", 46, "Yokohama"),
    ("47610", 48, "Nagano"),
    ("47604", 54, "Niigata"),
    ("47638", 49, "Kofu"),
    ("47656", 50, "Shizuoka"),
    ("47636", 51, "Nagoya"),
    ("47607", 55, "Toyama"),
    ("47605", 56, "Kanazawa"),
    ("47616", 57, "Fukui"),
    ("47651", 53, "Tsu"),
    ("47761", 60, "Hikone"),
    ("47759", 61, "Kyoto"),
    ("47772", 62, "Osaka"),
    ("47770", 63, "Kobe"),
    ("47780", 64, "Nara"),
    ("47777", 65, "Wakayama"),
    ("47746", 69, "Tottori"),
    ("47741", 68, "Matsue"),
    ("47768", 66, "Okayama"),
    ("47765", 67, "Hiroshima"),
    ("47784", 81, "Yamaguchi"),
    ("47891", 72, "Takamatsu"),
    ("47887", 73, "Matsuyama"),
    ("47893", 74, "Kochi"),
    ("47895", 71, "Tokushima"),
    ("47807", 82, "Fukuoka"),
    ("47813", 85, "Saga"),
    ("47817", 84, "Nagasaki"),
    ("47819", 86, "Kumamoto"),
    ("47815", 83, "Oita"),
    ("47830", 87, "Miyazaki"),
    ("47827", 88, "Kagoshima"),
    ("47936", 91, "Naha"),
]

YEARS = range(2019, 2025)
REQUEST_DELAY = 0.5
MAX_RETRIES = 3

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def weather_text_to_cloud(text: str) -> float:
    """
    Convert JMA weather summary text to estimated cloud cover (0-10).

    Base categories:
      快晴 -> 0.5
      晴   -> 5.0
      薄曇 -> 6.5
      曇   -> 9.5
      雨/大雨/雪/大雪/雷雨/みぞれ/霧/霧雨 -> 9.5

    Modifiers apply weighted averaging:
      "X一時Y" (X briefly Y) -> 0.7*X + 0.3*Y
      "X時々Y" (X sometimes Y) -> 0.6*X + 0.4*Y
      "X後Y" (X then Y) -> 0.5*X + 0.5*Y
    """
    if not text or text.strip() in ("", "--", "×"):
        return np.nan

    text = text.strip()

    def base_cloud(w: str) -> float:
        if "快晴" in w:
            return 0.5
        if "薄曇" in w:
            return 6.5
        if "晴" in w:
            return 5.0
        if "曇" in w:
            return 9.5
        # Precipitation implies overcast
        for kw in ["大雨", "雨", "大雪", "雪", "雷", "みぞれ", "霧雨", "霧"]:
            if kw in w:
                return 9.5
        return 5.0  # unknown -> neutral

    # Try to split on modifiers
    for sep, w1, w2 in [("一時", 0.7, 0.3), ("時々", 0.6, 0.4), ("後", 0.5, 0.5)]:
        if sep in text:
            parts = text.split(sep, 1)
            return w1 * base_cloud(parts[0]) + w2 * base_cloud(parts[1])

    return base_cloud(text)


def scrape_month(session: requests.Session, block_no: str, prec_no: int,
                 year: int, month: int) -> list[dict]:
    """
    Scrape one month of daily data from JMA daily_s1.php.
    Returns list of dicts with date, cloud_cover_day, cloud_cover_night.
    """
    url = "https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php"
    params = {
        "prec_no": str(prec_no),
        "block_no": block_no,
        "year": str(year),
        "month": str(month),
    }

    for attempt in range(MAX_RETRIES):
        try:
            resp = session.get(url, params=params, timeout=60)
            resp.encoding = "utf-8"
            if resp.status_code == 200:
                break
        except requests.exceptions.RequestException:
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
                continue
            return []
    else:
        return []

    soup = BeautifulSoup(resp.text, "lxml")

    # Find main data table (>30 rows)
    main_table = None
    for t in soup.find_all("table"):
        if len(t.find_all("tr")) > 30:
            main_table = t
            break

    if not main_table:
        return []

    records = []
    for tr in main_table.find_all("tr"):
        cells = [td.get_text(strip=True) for td in tr.find_all("td")]
        if len(cells) < 20:
            continue
        try:
            day = int(cells[0])
        except (ValueError, IndexError):
            continue

        # Last 2 columns: weather summary daytime / nighttime
        weather_day = cells[-2] if len(cells) >= 2 else ""
        weather_night = cells[-1] if len(cells) >= 1 else ""

        cloud_day = weather_text_to_cloud(weather_day)
        cloud_night = weather_text_to_cloud(weather_night)

        records.append({
            "station_id": block_no,
            "date": f"{year}-{month:02d}-{day:02d}",
            "cloud_cover_day": cloud_day,
            "cloud_cover_night": cloud_night,
            "cloud_cover": np.nanmean([cloud_day, cloud_night]),
            "weather_day": weather_day,
            "weather_night": weather_night,
        })

    return records


def scrape_all(max_stations: int = None) -> pd.DataFrame:
    """Scrape all stations and years."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if CACHE_FILE.exists():
        logger.info("Cache exists: %s", CACHE_FILE)
        return pd.read_parquet(CACHE_FILE)

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (research)"})

    stations = STATIONS[:max_stations] if max_stations else STATIONS
    all_records = []

    total = len(stations) * len(YEARS) * 12
    done = 0

    for s_idx, (block_no, prec_no, name) in enumerate(stations):
        # Per-station cache
        station_cache = RAW_DIR / f"cloud_{block_no}.parquet"
        if station_cache.exists():
            logger.info("[%d/%d] %s: cached", s_idx + 1, len(stations), name)
            df_cached = pd.read_parquet(station_cache)
            all_records.extend(df_cached.to_dict("records"))
            done += len(YEARS) * 12
            continue

        logger.info("[%d/%d] %s ...", s_idx + 1, len(stations), name)
        station_records = []

        for year in YEARS:
            for month in range(1, 13):
                records = scrape_month(session, block_no, prec_no, year, month)
                station_records.extend(records)
                done += 1
                time.sleep(REQUEST_DELAY)

            if done % 60 == 0:
                logger.info("  Progress: %d/%d months (%.0f%%)", done, total, 100 * done / total)

        if station_records:
            df_station = pd.DataFrame(station_records)
            df_station.to_parquet(station_cache, index=False)
            all_records.extend(station_records)
            logger.info("  %s: %d days saved", name, len(station_records))

    if not all_records:
        logger.warning("No data scraped")
        return pd.DataFrame()

    df = pd.DataFrame(all_records)
    df["date"] = pd.to_datetime(df["date"])
    df.to_parquet(CACHE_FILE, index=False)
    logger.info("Saved: %s (%d records)", CACHE_FILE, len(df))
    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-stations", type=int, default=None)
    args = parser.parse_args()

    df = scrape_all(max_stations=args.max_stations)
    if not df.empty:
        logger.info("Cloud cover stats: mean=%.2f, std=%.2f, null=%d",
                     df["cloud_cover"].mean(), df["cloud_cover"].std(),
                     df["cloud_cover"].isna().sum())


if __name__ == "__main__":
    main()
