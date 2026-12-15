"""Which nights are full-moon nights."""
import ephem
import pandas as pd

import config as C


def illuminated_fraction(date: pd.Timestamp) -> float:
    """Fraction of the lunar disc lit, seen from the centre of the Earth, at 21:00 JST of the date."""
    moon = ephem.Moon()
    moon.compute(ephem.Date(date.strftime("%Y/%m/%d") + f" {C.MOON_HOUR_UTC:02d}:00:00"))
    return float(moon.moon_phase)


def lunation(date: pd.Timestamp) -> str:
    """The lunar cycle of the date: the day (UTC) of the last new moon before 21:00 JST of the date."""
    d = ephem.Date(date.strftime("%Y/%m/%d") + f" {C.MOON_HOUR_UTC:02d}:00:00")
    return str(ephem.Date(ephem.previous_new_moon(d)).datetime().date())


def night_table(holiday_code: pd.Series) -> pd.DataFrame:
    """One row per study night: full moon, holiday marks and the time stratum."""
    nights = pd.date_range(C.FIRST_NIGHT, C.LAST_NIGHT, freq="D")
    t = pd.DataFrame({"night": nights})
    t["moon_fraction"] = [illuminated_fraction(d) for d in nights]
    t["full_moon"] = (t["moon_fraction"] >= C.FULL_MOON_FRACTION).astype(int)
    t["lunation"] = [lunation(d) for d in nights]
    code = t["night"].map(holiday_code)
    if code.isna().any():
        raise ValueError(f"{int(code.isna().sum())} study nights have no holiday code")
    t["holiday"] = (code == C.HOLIDAY_CODE).astype(int)
    t["pre_holiday"] = (code == C.PRE_HOLIDAY_CODE).astype(int)
    t["year"] = t["night"].dt.year
    t["month"] = t["night"].dt.month
    t["weekday"] = t["night"].dt.weekday
    t["stratum"] = (t["year"] * 100 + t["month"]) * 10 + t["weekday"]
    return t
