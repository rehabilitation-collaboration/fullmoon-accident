"""Settings for the re-analysis (v2). Every fixed value used by the v2 scripts lives here.

The analysis plan these values implement is fixed before any result was computed
(design sheet of 2026-12-14). Changing a value here changes the analysis.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RAW_DEFAULT = REPO / "data" / "raw"
RESULTS = HERE / "results"
STATIONS_FILE = HERE / "stations.tsv"

# Study nights: a night starts at 09:00 JST on its date and ends at 09:00 JST the next day.
FIRST_NIGHT = "2019-01-01"
LAST_NIGHT = "2024-12-31"
NIGHT_START_HOUR = 9
# Accidents reported late are in later files, so every file from 2019 to 2025 is read.
NPA_FILE_YEARS = range(2019, 2026)
NPA_ENCODING = "cp932"

# NPA code tables (police code sheet): 昼夜 22 = night proper (夜-夜).
# 21 = after sunset (夜-暮) and 23 = before sunrise (夜-明) are not counted.
NIGHT_CODE = 22
# 祝日 column: 1 = public holiday, 2 = day before a public holiday, 3 = other.
HOLIDAY_CODE = 1
PRE_HOLIDAY_CODE = 2

# NPA column names (full-width spaces as in the files).
COLS = {
    "pref": "都道府県コード",
    "police": "警察署等コード",
    "record": "本票番号",
    "year": "発生日時　　年",
    "month": "発生日時　　月",
    "day": "発生日時　　日",
    "hour": "発生日時　　時",
    "minute": "発生日時　　分",
    "daynight": "昼夜",
    "holiday": "祝日(発生年月日)",
    "lat": "地点　緯度（北緯）",
    "lon": "地点　経度（東経）",
    "weather": "天候",
}
# Police weather at the scene (天候): 1 = fine (晴, cloud about 80% or less); every other code is "other".
# Added after the first results, on review (the first version described such a subgroup analysis as planned,
# although its analysis plan did not include it, and did not run it).
POLICE_CLEAR_CODE = 1
JAPAN_LAT = (24.0, 46.0)
JAPAN_LON = (122.0, 146.0)

# Full moon: illuminated fraction seen from the centre of the Earth at 21:00 JST
# (12:00 UTC) on the night's date. No moon-age condition.
MOON_HOUR_UTC = 12
FULL_MOON_FRACTION = 0.98

# JMA night weather summary (18:00-06:00) read as cloud cover in tenths.
# Base values and weights are those of the original paper; the order of the
# separators is corrected (後 first, as JMA defines のち as a change within the period), and a
# phrase is split at every separator, not once.
CLOUD_BASE = [("快晴", 0.5), ("薄曇", 6.5), ("晴", 5.0), ("曇", 9.5)]
CLOUD_PRECIP_WORDS = ["大雨", "雨", "大雪", "雪", "雷", "みぞれ", "霧雨", "霧"]
CLOUD_PRECIP_VALUE = 9.5
CLOUD_SEPARATORS = [("後一時", 0.7, 0.3), ("後時々", 0.6, 0.4), ("後", 0.5, 0.5),
                    ("一時", 0.7, 0.3), ("時々", 0.6, 0.4)]
CLOUD_MISSING_TEXTS = {"", "--", "×"}
CLOUD_ACCOMPANY_MARK = "、"  # "、雷を伴う" and the like are dropped before reading
CLOUD_SPLIT = 7.0  # the split of the original paper: <=7 vs >7 tenths

# Stations: the 48 of the original 50 that have a night summary. Chiba (47682) and
# Yamaguchi (47784) have none on any night; three other files are not used.
UNUSED_CLOUD_FILES = {"47682", "47784", "47632", "47648", "47762"}

# Sensitivity analyses.
COVID_YEARS = (2020, 2021)
NEAR_KM = 30.0
NB_LOG_ALPHA_BOUNDS = (-12.0, 3.0)  # search range of log(alpha) for the negative binomial
EARTH_RADIUS_KM = 6371.0

ALPHA = 0.05
Z95 = 1.959963984540054
