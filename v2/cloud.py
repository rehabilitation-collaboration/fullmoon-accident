"""Cloud cover of each station's night, and the nearest station of each accident."""
from pathlib import Path

import numpy as np
import pandas as pd

import config as C


def _base(part: str) -> float:
    for word, value in C.CLOUD_BASE:
        if word in part:
            return value
    if any(w in part for w in C.CLOUD_PRECIP_WORDS):
        return C.CLOUD_PRECIP_VALUE
    return np.nan  # a word the table does not know: left empty and counted


def _read(text: str) -> float:
    for sep, w_left, w_right in C.CLOUD_SEPARATORS:
        if sep in text:
            left, right = text.split(sep, 1)
            if left and right:
                return w_left * _read(left) + w_right * _read(right)
    return _base(text)


def text_to_cloud(text) -> float:
    """JMA night summary text -> cloud cover in tenths (NaN when missing or not readable)."""
    if text is None or (isinstance(text, float) and np.isnan(text)):
        return np.nan
    t = str(text).strip()
    if t in C.CLOUD_MISSING_TEXTS:
        return np.nan
    t = t.split(C.CLOUD_ACCOMPANY_MARK, 1)[0]
    return _read(t)


def stations() -> pd.DataFrame:
    s = pd.read_csv(C.STATIONS_FILE, sep="\t", dtype={"station_id": str})
    return s


def station_nights(raw_dir: Path, flow: dict) -> pd.DataFrame:
    """Cloud cover of every used station on every study night."""
    ids = stations()["station_id"]
    parts = [pd.read_parquet(raw_dir / "jma" / f"cloud_{sid}.parquet") for sid in ids]
    st = pd.concat(parts, ignore_index=True)[["station_id", "date", "weather_night"]]
    st["station_id"] = st["station_id"].astype(str)
    st["night"] = pd.to_datetime(st["date"].astype(str).str[:10])
    st = st[(st["night"] >= C.FIRST_NIGHT) & (st["night"] <= C.LAST_NIGHT)]
    text = st["weather_night"].fillna("").astype(str).str.strip()
    st["cloud"] = text.map(text_to_cloud)
    flow["station_nights"] = len(st)
    flow["station_nights_text_missing"] = int(text.isin(C.CLOUD_MISSING_TEXTS).sum())
    flow["station_nights_text_unreadable"] = int((~text.isin(C.CLOUD_MISSING_TEXTS) & st["cloud"].isna()).sum())
    if set(st["station_id"]) & C.UNUSED_CLOUD_FILES:
        raise ValueError("an unused station entered the analysis")
    return st[["station_id", "night", "cloud"]].reset_index(drop=True)


def great_circle_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp, dl = p2 - p1, np.radians(lon2) - np.radians(lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * C.EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def nearest_station(lat: np.ndarray, lon: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Nearest of the used stations and its distance in km, for each point."""
    s = stations()
    d = great_circle_km(lat[:, None], lon[:, None], s["lat"].values[None, :], s["lon"].values[None, :])
    i = d.argmin(axis=1)
    return s["station_id"].values[i], d[np.arange(len(i)), i]
