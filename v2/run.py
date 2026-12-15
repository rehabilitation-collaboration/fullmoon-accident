"""Run the v2 re-analysis and write every number to v2/results/results.json.

Usage (from the repository root):
    python -I v2/run.py [--raw <folder holding npa/ and jma/>]
Then build the tables and the figure:
    python -I v2/report.py
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import ephem
import numpy as np
import pandas as pd
import scipy
from statsmodels import __version__ as sm_version

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cloud  # noqa: E402
import config as C  # noqa: E402
import data  # noqa: E402
import moon  # noqa: E402
import stats  # noqa: E402

MAIN_COLS = ["full_moon", "holiday", "pre_holiday"]
CLOUD_COLS = ["full_moon", "cloudy", "full_moon_x_cloudy", "holiday", "pre_holiday"]


def fit_facts(fit: dict, d: pd.DataFrame) -> dict:
    fm = d["full_moon"] == 1
    return {"phi": fit["phi"], "df_resid": fit["df_resid"], "llf": fit["llf"], "events": fit["n_events"],
            "rows": fit["n_rows"], "strata": fit["n_strata"], "clusters": fit["n_clusters"], "full_moon_rows": int(fm.sum()),
            "full_moon_events": int(d.loc[fm, "count"].sum())}


def dropped(before: pd.DataFrame, after: pd.DataFrame) -> dict:
    return {"rows": len(before) - len(after), "events": int(before["count"].sum() - after["count"].sum()),
            "strata": int(before["stratum"].nunique() - after["stratum"].nunique())}


def national_counts(nights: pd.DataFrame, acc: pd.DataFrame) -> pd.DataFrame:
    t = nights.copy()
    t["count"] = t["night"].map(acc.groupby("night").size()).fillna(0).astype(int)
    return t


def fit_main(t: pd.DataFrame) -> dict:
    d = stats.informative(t)
    f = stats.conditional_poisson(d, MAIN_COLS, cluster="lunation")
    return {"full_moon": stats.contrast(f, {"full_moon": 1}),
            "planned_se": {"full_moon": stats.contrast(stats.planned(f), {"full_moon": 1})},
            **fit_facts(f, d), "dropped": dropped(t, d)}


def station_counts(nights: pd.DataFrame, acc: pd.DataFrame, sn: pd.DataFrame) -> pd.DataFrame:
    """One row per station and night with a cloud value; count = accidents whose nearest station it is."""
    cnt = acc.groupby(["station_id", "night"]).size().rename("count").reset_index()
    t = sn.dropna(subset=["cloud"]).merge(
        nights[["night", "full_moon", "holiday", "pre_holiday", "stratum", "year", "lunation"]], on="night")
    t = t.merge(cnt, on=["station_id", "night"], how="left")
    t["count"] = t["count"].fillna(0).astype(int)
    t["cloudy"] = (t["cloud"] > C.CLOUD_SPLIT).astype(int)
    t["full_moon_x_cloudy"] = t["full_moon"] * t["cloudy"]
    t["stratum"] = t["station_id"] + "-" + t["stratum"].astype(str)
    return t


def fit_cloud(t: pd.DataFrame) -> dict:
    d = stats.informative(t)
    f = stats.conditional_poisson(d, CLOUD_COLS, cluster="lunation")
    groups = {}
    for name, flag in (("clear_le7", 0), ("cloudy_gt7", 1)):
        g = d[d["cloudy"] == flag]
        groups[name] = {"rows": len(g), "events": int(g["count"].sum()),
                        "full_moon_rows": int(g["full_moon"].sum()),
                        "full_moon_events": int(g.loc[g["full_moon"] == 1, "count"].sum())}
    fp = stats.planned(f)
    fn = stats.conditional_poisson(d, CLOUD_COLS, cluster="night")
    return {"clear_le7": stats.contrast(f, {"full_moon": 1}),
            "cloudy_gt7": stats.contrast(f, {"full_moon": 1, "full_moon_x_cloudy": 1}),
            "ratio_cloudy_to_clear": stats.contrast(f, {"full_moon_x_cloudy": 1}),
            "night_clustered_se": {"clear_le7": stats.contrast(fn, {"full_moon": 1}),
                                   "cloudy_gt7": stats.contrast(fn, {"full_moon": 1, "full_moon_x_cloudy": 1}),
                                   "ratio_cloudy_to_clear": stats.contrast(fn, {"full_moon_x_cloudy": 1})},
            "planned_se": {"clear_le7": stats.contrast(fp, {"full_moon": 1}),
                           "cloudy_gt7": stats.contrast(fp, {"full_moon": 1, "full_moon_x_cloudy": 1}),
                           "ratio_cloudy_to_clear": stats.contrast(fp, {"full_moon_x_cloudy": 1})},
            "groups": groups, **fit_facts(f, d), "dropped": dropped(t, d)}


def police_weather_counts(nights: pd.DataFrame, acc: pd.DataFrame) -> pd.DataFrame:
    """Two rows per night: accidents with police weather clear, and all other accidents (strata by weather group)."""
    clear = pd.to_numeric(acc["weather"], errors="coerce").eq(C.POLICE_CLEAR_CODE)
    rows = []
    for other, part in ((0, acc[clear]), (1, acc[~clear])):
        t = nights.copy()
        t["count"] = t["night"].map(part.groupby("night").size()).fillna(0).astype(int)
        t["other"] = other
        t["full_moon_x_other"] = t["full_moon"] * other
        t["stratum"] = t["stratum"].astype(str) + f"-{other}"
        rows.append(t)
    return pd.concat(rows, ignore_index=True)


def fit_police_weather(t: pd.DataFrame) -> dict:
    d = stats.informative(t)
    cols = ["full_moon", "full_moon_x_other", "holiday", "pre_holiday"]
    f = stats.conditional_poisson(d, cols, cluster="lunation")
    fn = stats.conditional_poisson(d, cols, cluster="night")

    def three(fit):
        return {"clear": stats.contrast(fit, {"full_moon": 1}),
                "other": stats.contrast(fit, {"full_moon": 1, "full_moon_x_other": 1}),
                "ratio_other_to_clear": stats.contrast(fit, {"full_moon_x_other": 1})}
    return {**three(f), "night_clustered_se": three(fn), "planned_se": three(stats.planned(f)), "phi": f["phi"],
            "events_clear": int(d.loc[d["other"] == 0, "count"].sum()),
            "events_other": int(d.loc[d["other"] == 1, "count"].sum()), "clusters": f["n_clusters"]}


def describe(nat: pd.DataFrame, st: pd.DataFrame, acc_st: pd.DataFrame) -> dict:
    fm = nat["full_moon"] == 1
    per_station = acc_st.groupby("station_id").size()
    return {
        "nights": len(nat), "full_moon_nights": int(fm.sum()), "events": int(nat["count"].sum()),
        "mean_per_night_full_moon": float(nat.loc[fm, "count"].mean()),
        "mean_per_night_other": float(nat.loc[~fm, "count"].mean()),
        "variance_to_mean_per_night": float(nat["count"].var() / nat["count"].mean()),
        "station_nights_with_cloud": len(st), "share_station_nights_cloudy": float(st["cloudy"].mean()),
        "events_in_clear_station_nights": int(st.loc[st["cloudy"] == 0, "count"].sum()),
        "events_in_cloudy_station_nights": int(st.loc[st["cloudy"] == 1, "count"].sum()),
        "stations": int(per_station.size), "events_per_station_min": int(per_station.min()),
        "events_per_station_max": int(per_station.max()),
        "distance_km_median": float(acc_st["distance_km"].median()),
        "distance_km_max": float(acc_st["distance_km"].max()),
        "share_within_near_km": float((acc_st["distance_km"] <= C.NEAR_KM).mean()),
    }


def fingerprints(raw: Path) -> dict:
    files = [raw / "npa" / str(y) / f"honhyo_{y}.csv" for y in C.NPA_FILE_YEARS]
    files += [raw / "jma" / f"cloud_{s}.parquet" for s in cloud.stations()["station_id"]]
    return {str(f.relative_to(raw)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def main(raw: Path) -> dict:
    flow: dict = {}
    acc_all = data.read_all(raw)
    flow["duplicated_records_across_files"] = data.duplicated_records(acc_all)
    if flow["duplicated_records_across_files"]:
        raise ValueError("the same accident appears in two files")
    nights = moon.night_table(data.holiday_codes(acc_all, flow))
    acc = data.night_accidents(acc_all, flow)
    nat = national_counts(nights, acc)

    placed = acc[acc["has_place"]].copy()
    placed["station_id"], placed["distance_km"] = cloud.nearest_station(placed["lat"].to_numpy(), placed["lon"].to_numpy())
    sn = cloud.station_nights(raw, flow)
    st = station_counts(nights, placed, sn)
    with_cloud = placed.merge(sn.dropna(subset=["cloud"])[["station_id", "night"]], on=["station_id", "night"])
    flow["night_with_place_and_station_cloud"] = len(with_cloud)
    near = placed[placed["distance_km"] <= C.NEAR_KM]
    no_covid = ~nat["year"].isin(C.COVID_YEARS)

    results = {
        "flow": flow,
        "moon": {"full_moon_nights": int(nights["full_moon"].sum()),
                 "min_fraction_on_full_moon_nights": float(nights.loc[nights.full_moon == 1, "moon_fraction"].min())},
        "describe": describe(nat, st, with_cloud),
        "main": fit_main(nat),
        "cloud": fit_cloud(st),
        "police_weather": fit_police_weather(police_weather_counts(nights, acc)),
        "sensitivity": {
            "main_without_covid_years": fit_main(nat[no_covid]),
            "cloud_without_covid_years": fit_cloud(st[~st["year"].isin(C.COVID_YEARS)]),
            "main_negative_binomial": stats.negative_binomial(stats.informative(nat), MAIN_COLS),
            "cloud_within_near_km": fit_cloud(station_counts(nights, near, sn)),
        },
        "settings": {"near_km": C.NEAR_KM, "cloud_split": C.CLOUD_SPLIT, "covid_years": list(C.COVID_YEARS),
                     "full_moon_fraction": C.FULL_MOON_FRACTION, "first_night": C.FIRST_NIGHT,
                     "last_night": C.LAST_NIGHT},
        "inputs_sha256": fingerprints(raw),
        "software": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__,
                     "scipy": scipy.__version__, "statsmodels": sm_version, "ephem": ephem.__version__},
    }
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=C.RAW_DEFAULT)
    args = ap.parse_args()
    res = main(args.raw.expanduser().resolve())
    C.RESULTS.mkdir(parents=True, exist_ok=True)
    out = C.RESULTS / "results.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {out}")
