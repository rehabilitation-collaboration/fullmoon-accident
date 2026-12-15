"""Read the NPA accident files and turn them into night-level records."""
from pathlib import Path

import numpy as np
import pandas as pd

import config as C


def dms_to_degrees(packed: pd.Series) -> pd.Series:
    """NPA packs degrees, minutes and milliseconds of arc into one integer (ddmmsssss or dddmmsssss)."""
    v = pd.to_numeric(packed, errors="coerce").astype(float)
    deg = np.floor(v / 10_000_000)
    minute = np.floor((v % 10_000_000) / 100_000)
    sec = (v % 100_000) / 1000.0
    out = deg + minute / 60.0 + sec / 3600.0
    return out.where(v > 0)


def night_date(occurred: pd.Series) -> pd.Series:
    """The date of the night an accident belongs to (a night runs from 09:00 to 09:00 JST)."""
    day = occurred.dt.normalize()
    return day.where(occurred.dt.hour >= C.NIGHT_START_HOUR, day - pd.Timedelta(days=1))


def read_file(path: Path) -> pd.DataFrame:
    """One NPA main-record file, only the columns the analysis uses, with plain names."""
    cols = list(C.COLS.values())
    df = pd.read_csv(path, encoding=C.NPA_ENCODING, usecols=cols, dtype=str)
    df = df.rename(columns={v: k for k, v in C.COLS.items()})
    num = ["year", "month", "day", "hour", "minute", "daynight", "holiday"]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce")
    df["occurred"] = pd.to_datetime(df[["year", "month", "day", "hour", "minute"]], errors="coerce")
    df["lat"] = dms_to_degrees(df["lat"])
    df["lon"] = dms_to_degrees(df["lon"])
    df["file"] = path.name
    return df.drop(columns=["year", "month", "day", "hour", "minute"])


def read_all(raw_dir: Path) -> pd.DataFrame:
    files = [raw_dir / "npa" / str(y) / f"honhyo_{y}.csv" for y in C.NPA_FILE_YEARS]
    missing = [str(f) for f in files if not f.exists()]
    if missing:
        raise FileNotFoundError("NPA files not found: " + ", ".join(missing))
    return pd.concat([read_file(f) for f in files], ignore_index=True)


def holiday_codes(acc: pd.DataFrame, flow: dict) -> pd.Series:
    """Holiday code (1 holiday, 2 day before, 3 other) for every calendar date: the code most records
    of that date carry. A few dates have stray records with another code; they are counted in flow."""
    d = acc.dropna(subset=["occurred", "holiday"])
    t = d.groupby([d["occurred"].dt.normalize(), "holiday"]).size().unstack(fill_value=0)
    in_study = (t.index >= C.FIRST_NIGHT) & (t.index <= C.LAST_NIGHT)
    mixed = (t > 0).sum(axis=1) > 1
    flow["study_dates_with_mixed_holiday_codes"] = int((mixed & in_study).sum())
    flow["records_disagreeing_with_their_date_holiday_code"] = int((t.sum(axis=1) - t.max(axis=1))[in_study].sum())
    return t.idxmax(axis=1).astype(int)


def duplicated_records(acc: pd.DataFrame) -> int:
    """Records that appear twice across the yearly files (same police key, time and place)."""
    key = ["pref", "police", "record", "occurred", "lat", "lon"]
    return int(acc.duplicated(subset=key).sum())


def night_accidents(acc: pd.DataFrame, flow: dict) -> pd.DataFrame:
    """Accidents of the night proper whose night falls in the study period."""
    flow["records_in_files"] = len(acc)
    acc = acc.dropna(subset=["occurred"])
    flow["records_with_valid_time"] = len(acc)
    acc = acc.assign(night=night_date(acc["occurred"]))
    acc = acc[(acc["night"] >= C.FIRST_NIGHT) & (acc["night"] <= C.LAST_NIGHT)]
    flow["records_in_study_nights"] = len(acc)
    flow["of_which_from_later_files"] = int((acc["file"].str[-8:-4].astype(int) > acc["night"].dt.year).sum())
    night = acc[acc["daynight"] == C.NIGHT_CODE].copy()
    flow["night_proper_code_22"] = len(night)
    in_japan = night["lat"].between(*C.JAPAN_LAT) & night["lon"].between(*C.JAPAN_LON)
    night["has_place"] = in_japan
    flow["night_with_place"] = int(in_japan.sum())
    return night.reset_index(drop=True)
