"""
02_parse_npa.py
Parse NPA traffic accident CSV files (Shift_JIS) and produce a cleaned Parquet file.

Input:  data/raw/npa/{year}/honhyo_{year}.csv   (main record, 58 columns)
        data/raw/npa/{year}/hojuhyo_{year}.csv  (supplementary record)
Output: data/processed/accidents_clean.parquet

Key transformations:
  1. Decode Shift_JIS (CP932) encoding
  2. Convert date/time columns to a single datetime
  3. Convert lat/lon from packed degree-minute-second integer to decimal degrees
  4. Derive accident_category from 事故類型 and 当事者種別
  5. Merge honhyo and hojuhyo on the composite key (pref + station + record number)

Column reference (from NPA file definition sheet):
  Col index (1-based) -> Japanese name -> description
   2  都道府県コード        prefecture code (01-47)
   3  警察署等コード        police station code
   4  本票番号             main record number (join key)
   5  事故内容             accident severity (死亡/重傷/軽傷)
   6  死者数               fatality count
   7  負傷者数             injury count
  12  発生年              year of occurrence
  13  発生月              month
  14  発生日              day
  15  発生時               hour
  16  発生分              minute
  17  昼夜                day/night code (see DAYNIGHT_MAP)
  18  天候                weather code (see WEATHER_MAP)
  34  事故類型             accident type code (see ACCIDENT_TYPE_MAP)
  37  当事者種別（当事者A）  party A vehicle type code
  38  当事者種別（当事者B）  party B vehicle type code
  55  地点_緯度（北緯）    latitude: 9-digit packed DMS integer (ddmmss.sss * 1000)
  56  地点_経度（東経）    longitude: 10-digit packed DMS integer (dddmmss.sss * 1000)
  57  曜日                day-of-week code (1=Monday ... 7=Sunday)
  58  祝日                holiday flag (1=holiday, 0=not)

Supplementary record (hojuhyo) key columns:
  2  都道府県コード
  3  警察署等コード
  4  本票番号
  5  補充票番号           party sequence number (1=first party, 2=second, ...)
  6  当事者種別           vehicle/person type code

Accident type codes (事故類型):
  01xx -> 人対車両 (vehicle-vs-pedestrian)
  21xx -> 車両相互 (vehicle-vs-vehicle)
  41xx -> 車両単独 (single vehicle)
  61xx -> 列車 (train crossing)

Party type codes (当事者種別) - subset used for category derivation:
  03, 04  -> passenger car (乗用車, 貨物用乗用車)
  11, 12  -> truck/lorry (大型貨物)
  21, 22  -> light truck (軽貨物)
  31-36   -> motorcycle/moped (二輪車)
  51, 52  -> bicycle (自転車)
  61      -> pedestrian (歩行者)
  71-73   -> other (その他)

NOTE: Exact column names (Japanese) in the CSV header may vary slightly by year.
      Run `python 02_parse_npa.py --inspect-only` to print the actual column names
      from a single file before running the full pipeline.
"""

import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd

# -----------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------
RAW_DIR = Path(__file__).parent.parent / "data" / "raw" / "npa"
PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "accidents_clean.parquet"
YEARS = list(range(2019, 2025))

# Encoding of NPA CSV files
NPA_ENCODING = "cp932"  # Shift_JIS / Windows-31J

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------
# Code tables
# -----------------------------------------------------------------------
# Verified from 2023 honhyo actual data (2026-03-24)
# 事故類型 uses simple integer codes (not 4-digit)
ACCIDENT_TYPE_MAP = {
    1: "pedestrian_vehicle",   # 人対車両
    21: "vehicle_vehicle",     # 車両相互
    41: "single_vehicle",      # 車両単独
    61: "train",               # 列車
}

# 当事者種別 codes (verified from 2023 data value_counts)
PARTY_TYPE_PEDESTRIAN = {61}
PARTY_TYPE_BICYCLE = {51, 52}        # 自転車, 電動アシスト自転車
PARTY_TYPE_MOTORCYCLE = {31, 32, 33, 34, 35, 36}  # 二輪車各種
PARTY_TYPE_CAR = {3, 4}              # 普通乗用車, 軽乗用車
PARTY_TYPE_TRUCK = {11, 12, 13, 14, 17, 21, 22, 23, 24}  # 貨物車各種
# 0=不明, 1=大型乗用, 2=マイクロバス, 5=特殊車, 7=緊急車
# 75,76=その他（車両単独のB側に出現）

# 昼夜 6-code system (verified from 2023 data)
DAYNIGHT_MAP = {
    11: "daytime",       # 昼-明
    12: "daytime",       # 昼-昼間
    13: "daytime",       # 昼-暮
    21: "dusk",          # 夜-薄暮
    22: "night",         # 夜-夜間(照明あり)
    23: "night_dark",    # 夜-夜間(照明なし)
}

WEATHER_MAP = {
    1: "clear",     # 晴
    2: "cloudy",    # 曇
    3: "rain",      # 雨
    4: "snow",      # 雪
    5: "fog",       # 霧
}

# -----------------------------------------------------------------------
# Utility functions
# -----------------------------------------------------------------------

def dms_int_to_decimal(dms_int: int) -> float:
    """
    Convert NPA's packed degree-minute-second integer to decimal degrees.

    Format: the integer represents ddmmss.sss * 1000 (all digits concatenated).
    - latitude (9 digits):  dd mm sssss  (2+2+5 digits)
    - longitude (10 digits): ddd mm sssss (3+2+5 digits)

    Example: 333440727 -> 33 deg 34 min 40.727 sec -> 33.578535 deg

    Algorithm (using modular arithmetic, consistent with community implementations):
      degree = dms_int // 10_000_000
      minute = (dms_int % 10_000_000) // 100_000
      second = (dms_int % 100_000) / 1000.0
      decimal = degree + minute / 60.0 + second / 3600.0
    """
    if pd.isna(dms_int) or dms_int == 0:
        return np.nan
    dms_int = int(dms_int)
    degree = dms_int // 10_000_000
    minute = (dms_int % 10_000_000) // 100_000
    second = (dms_int % 100_000) / 1000.0
    return degree + minute / 60.0 + second / 3600.0


def build_record_key(df: pd.DataFrame) -> pd.Series:
    """
    Build composite join key: prefecture_code + station_code + record_number.
    Used to join honhyo and hojuhyo.
    """
    # TODO: verify exact column names after inspecting actual CSV
    pref = df["都道府県コード"].astype(str).str.zfill(2)
    station = df["警察署等コード"].astype(str).str.zfill(3)
    record = df["本票番号"].astype(str)
    return pref + "-" + station + "-" + record


def load_honhyo(year: int) -> pd.DataFrame:
    """Load and minimally parse one year's honhyo (main record) CSV."""
    path = RAW_DIR / str(year) / f"honhyo_{year}.csv"
    if not path.exists():
        logger.warning("honhyo not found for year %d: %s", year, path)
        return pd.DataFrame()

    logger.info("Loading honhyo %d ...", year)
    df = pd.read_csv(path, encoding=NPA_ENCODING, low_memory=False)
    logger.info("  Loaded %d rows, %d cols", len(df), len(df.columns))
    return df


def load_hojuhyo(year: int) -> pd.DataFrame:
    """Load one year's hojuhyo (supplementary record) CSV."""
    path = RAW_DIR / str(year) / f"hojuhyo_{year}.csv"
    if not path.exists():
        logger.warning("hojuhyo not found for year %d: %s", year, path)
        return pd.DataFrame()

    logger.info("Loading hojuhyo %d ...", year)
    df = pd.read_csv(path, encoding=NPA_ENCODING, low_memory=False)
    logger.info("  Loaded %d rows, %d cols", len(df), len(df.columns))
    return df


def inspect_columns(year: int = 2023) -> None:
    """Print actual column names from one year's CSV for debugging."""
    for file_type in ["honhyo", "hojuhyo"]:
        path = RAW_DIR / str(year) / f"{file_type}_{year}.csv"
        if not path.exists():
            print(f"[WARN] {path} not found")
            continue
        df = pd.read_csv(path, encoding=NPA_ENCODING, nrows=3)
        print(f"\n=== {file_type}_{year}.csv columns ({len(df.columns)} total) ===")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2d}: {col}")
        print("\nFirst row sample:")
        print(df.iloc[0].to_string())


# -----------------------------------------------------------------------
# Column name resolution
# NOTE: After inspecting actual CSVs, update these mappings if needed.
# The NPA CSVs use Japanese headers. Typical names are listed below
# but may include full-width spaces or slightly different kanji.
# -----------------------------------------------------------------------
# TODO: Run with --inspect-only on a downloaded file, then verify/update
# the column name strings below.

# Column names verified from 2023 actual CSV data.
# Uses full-width spaces (\u3000) in date/time columns, half-width A/B in party columns.

def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize column names: strip whitespace, map to standard English names.
    Handles full-width spaces (\u3000) in NPA CSV headers.
    """
    df.columns = [c.strip() for c in df.columns]

    rename_map = {}
    for col in df.columns:
        # Normalize full-width spaces for matching
        n = col.replace("\u3000", " ").strip()

        if n == "都道府県コード":
            rename_map[col] = "pref_code"
        elif n == "警察署等コード":
            rename_map[col] = "station_code"
        elif n == "本票番号":
            rename_map[col] = "record_no"
        elif n == "事故内容":
            rename_map[col] = "accident_severity"
        elif n == "死者数":
            rename_map[col] = "fatality_count"
        elif n == "負傷者数":
            rename_map[col] = "injury_count"
        elif n == "市区町村コード":
            rename_map[col] = "municipality_code"
        # Date/time: actual headers are '発生日時\u3000\u3000年' etc.
        # Match by last character after spaces (年/月/日/時/分)
        elif "発生日時" in n:
            suffix = n.rstrip()[-1]
            if suffix == "年":
                rename_map[col] = "occur_year"
            elif suffix == "月":
                rename_map[col] = "occur_month"
            elif suffix == "日":
                rename_map[col] = "occur_day"
            elif suffix == "時":
                rename_map[col] = "occur_hour"
            elif suffix == "分":
                rename_map[col] = "occur_minute"
        elif n == "昼夜":
            rename_map[col] = "daynight_code"
        elif n == "天候":
            rename_map[col] = "weather_code"
        elif n == "事故類型":
            rename_map[col] = "accident_type_code"
        elif "当事者種別" in n and "A" in n:
            rename_map[col] = "party_type_a"
        elif "当事者種別" in n and "B" in n:
            rename_map[col] = "party_type_b"
        elif "年齢" in n and "A" in n:
            rename_map[col] = "age_a"
        elif "年齢" in n and "B" in n:
            rename_map[col] = "age_b"
        elif "緯度" in n:
            rename_map[col] = "lat_raw"
        elif "経度" in n:
            rename_map[col] = "lon_raw"
        elif "曜日" in n:
            rename_map[col] = "weekday_code"
        elif "祝日" in n:
            rename_map[col] = "is_holiday"

    return df.rename(columns=rename_map)


def derive_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Convert separate year/month/day/hour/minute columns to a single datetime."""
    try:
        df["occurred_at"] = pd.to_datetime(
            {
                "year": df["occur_year"],
                "month": df["occur_month"],
                "day": df["occur_day"],
                "hour": df["occur_hour"],
                "minute": df["occur_minute"],
            },
            errors="coerce",
        )
    except KeyError as e:
        logger.error("Missing datetime column: %s. Run --inspect-only to check column names.", e)
        raise
    return df


def derive_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert packed DMS integers to decimal degree lat/lon."""
    df["lat"] = df["lat_raw"].apply(dms_int_to_decimal)
    df["lon"] = df["lon_raw"].apply(dms_int_to_decimal)

    # Sanity check: Japan bounding box (roughly 24-46N, 122-146E)
    invalid_lat = ~df["lat"].between(24, 46) & df["lat"].notna()
    invalid_lon = ~df["lon"].between(122, 146) & df["lon"].notna()
    n_invalid = (invalid_lat | invalid_lon).sum()
    if n_invalid > 0:
        logger.warning("  %d records with coordinates outside Japan bounding box", n_invalid)

    return df


def derive_accident_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive a simplified accident_category column from accident_type_code.

    Categories:
      pedestrian  - vehicle vs pedestrian (人対車両, type 01xx)
      bicycle     - vehicle vs bicycle (subset of 人対車両 or 車両相互)
      motorcycle  - motorcycle involved (二輪車, derived from party type)
      car_car     - vehicle vs vehicle (車両相互, type 21xx)
      single      - single vehicle (車両単独, type 41xx)
      train       - train crossing (列車, type 61xx)
      other       - anything else

    Note: bicycle and pedestrian categories overlap with type 01xx.
    Use party_type codes to distinguish bicycle vs pedestrian within 01xx.
    """
    def classify(row) -> str:
        # accident_type_code is a simple integer: 1, 21, 41, 61
        type_code = int(row.get("accident_type_code", 0) or 0)
        party_a = int(row.get("party_type_a", 0) or 0)
        party_b = int(row.get("party_type_b", 0) or 0)

        if type_code == 41:
            return "single"
        if type_code == 61:
            return "train"
        if type_code == 21:
            # vehicle-vs-vehicle; check for motorcycle involvement
            if party_a in PARTY_TYPE_MOTORCYCLE or party_b in PARTY_TYPE_MOTORCYCLE:
                return "motorcycle"
            if party_a in PARTY_TYPE_BICYCLE or party_b in PARTY_TYPE_BICYCLE:
                return "bicycle"
            return "car_car"
        if type_code == 1:
            # vehicle-vs-pedestrian/bicycle
            if party_a in PARTY_TYPE_BICYCLE or party_b in PARTY_TYPE_BICYCLE:
                return "bicycle"
            if party_a in PARTY_TYPE_PEDESTRIAN or party_b in PARTY_TYPE_PEDESTRIAN:
                return "pedestrian"
            return "pedestrian_vehicle_other"
        return "other"

    logger.info("  Deriving accident categories ...")
    df["accident_category"] = df.apply(classify, axis=1)
    return df


def process_year(year: int) -> pd.DataFrame:
    """Load, merge, and clean data for one year. Returns cleaned DataFrame."""
    honhyo = load_honhyo(year)
    if honhyo.empty:
        return pd.DataFrame()

    honhyo = rename_columns(honhyo)
    honhyo = derive_datetime(honhyo)
    honhyo = derive_coordinates(honhyo)

    # Add party type from hojuhyo if not already in honhyo
    # honhyo already has party A/B type directly; hojuhyo gives per-party detail
    # For the core analysis, party type A/B from honhyo is sufficient.
    honhyo = derive_accident_category(honhyo)

    # Map weather and daynight codes to labels
    honhyo["weather"] = honhyo["weather_code"].map(WEATHER_MAP).fillna("unknown")
    honhyo["daynight"] = honhyo["daynight_code"].map(DAYNIGHT_MAP).fillna("unknown")

    # Build composite join key for traceability
    honhyo["record_key"] = (
        honhyo["pref_code"].astype(str).str.zfill(2)
        + "-"
        + honhyo["station_code"].astype(str).str.zfill(3)
        + "-"
        + honhyo["record_no"].astype(str)
    )

    # Select and order output columns
    keep_cols = [
        "record_key",
        "occurred_at",
        "pref_code",
        "station_code",
        "record_no",
        "municipality_code",
        "lat",
        "lon",
        "lat_raw",
        "lon_raw",
        "accident_severity",
        "accident_type_code",
        "accident_category",
        "party_type_a",
        "party_type_b",
        "age_a",
        "age_b",
        "daynight_code",
        "daynight",
        "weather_code",
        "weather",
        "fatality_count",
        "injury_count",
        "weekday_code",
        "is_holiday",
    ]
    existing_cols = [c for c in keep_cols if c in honhyo.columns]
    missing_cols = [c for c in keep_cols if c not in honhyo.columns]
    if missing_cols:
        logger.warning("  Missing expected columns (check --inspect-only): %s", missing_cols)

    df_out = honhyo[existing_cols].copy()
    df_out["data_year"] = year

    logger.info(
        "  Year %d: %d records, %d null lat, %d null lon",
        year,
        len(df_out),
        df_out["lat"].isna().sum() if "lat" in df_out.columns else -1,
        df_out["lon"].isna().sum() if "lon" in df_out.columns else -1,
    )
    return df_out


def run_pipeline() -> None:
    """Run the full parse pipeline for all years and save to Parquet."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    frames = []
    for year in YEARS:
        df = process_year(year)
        if not df.empty:
            frames.append(df)

    if not frames:
        logger.error("No data loaded. Did you run 01_download_npa.py first?")
        return

    combined = pd.concat(frames, ignore_index=True)
    logger.info("Combined dataset (raw): %d total records", len(combined))

    # Filter: keep only 2019-2024 records (some files contain prior-year data)
    pre_filter = len(combined)
    combined = combined[combined["occurred_at"].dt.year.between(2019, 2024)].copy()
    logger.info("Filtered to 2019-2024: removed %d records", pre_filter - len(combined))

    # Filter: remove records outside Japan bounding box (24-46N, 122-146E)
    pre_filter = len(combined)
    valid_coords = (
        combined["lat"].between(24, 46) | combined["lat"].isna()
    ) & (
        combined["lon"].between(122, 146) | combined["lon"].isna()
    )
    combined = combined[valid_coords].copy()
    logger.info("Filtered invalid coordinates: removed %d records", pre_filter - len(combined))

    # Data quality report
    logger.info("=== Data Quality Report ===")
    logger.info("Total records: %d", len(combined))
    logger.info("Year range: %s - %s", combined["data_year"].min(), combined["data_year"].max())
    if "occurred_at" in combined.columns:
        logger.info(
            "Date range: %s - %s",
            combined["occurred_at"].min(),
            combined["occurred_at"].max(),
        )
    if "lat" in combined.columns:
        logger.info(
            "Lat range: %.4f - %.4f (null: %d)",
            combined["lat"].min(),
            combined["lat"].max(),
            combined["lat"].isna().sum(),
        )
    if "accident_category" in combined.columns:
        logger.info("Accident categories:\n%s", combined["accident_category"].value_counts().to_string())

    combined.to_parquet(OUTPUT_FILE, index=False)
    logger.info("Saved: %s", OUTPUT_FILE)


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse NPA traffic accident CSVs")
    parser.add_argument(
        "--inspect-only",
        action="store_true",
        help="Print column names from one year's CSV and exit (useful for debugging)",
    )
    parser.add_argument(
        "--inspect-year",
        type=int,
        default=2023,
        help="Year to inspect (default: 2023)",
    )
    args = parser.parse_args()

    if args.inspect_only:
        inspect_columns(args.inspect_year)
        return

    run_pipeline()


if __name__ == "__main__":
    main()
