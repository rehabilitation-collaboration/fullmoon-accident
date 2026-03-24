# REFERENCE: Full Moon x Traffic Accidents

## Data Sources

### 1. NPA Traffic Accident Open Data (警察庁 交通事故統計情報オープンデータ)

**Index page:** https://www.npa.go.jp/publications/statistics/koutsuu/opendata/index_opendata.html

**Year-specific pages:**
- 2019: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2019/opendata_2019.html
- 2020: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2020/opendata_2020.html
- 2021: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2021/opendata_2021.html
- 2022: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2022/opendata_2022.html
- 2023: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2023/opendata_2023.html
- 2024: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2024/opendata_2024.html

**Direct CSV URLs (confirmed URL pattern):**
```
https://www.npa.go.jp/publications/statistics/koutsuu/opendata/{year}/honhyo_{year}.csv
https://www.npa.go.jp/publications/statistics/koutsuu/opendata/{year}/hojuhyo_{year}.csv
```
Confirmed working: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2020/honhyo_2020.csv

**Code tables (CSV):** https://www.npa.go.jp/publications/statistics/koutsuu/opendata/koudohyou/koudohyou.html

**Encoding:** Shift_JIS (CP932)
**File sizes:** honhyo ~60MB/year, hojuhyo ~3MB/year
**Volume:** ~300,000 accidents/year -> ~1.8M total for 2019-2024

---

### 2. JMA Surface Meteorological Observation Data (気象庁 地上気象観測)

**Download portal:** https://www.data.jma.go.jp/risk/obsdl/

**Help pages:**
- Station selection: https://www.data.jma.go.jp/risk/obsdl/top/help1
- Variable selection: https://www.data.jma.go.jp/risk/obsdl/top/help2
- CSV format: https://www.data.jma.go.jp/risk/obsdl/top/help3

**Important:** Cloud cover (雲量) is observed ONLY at 気象官署 (meteorological observation stations, ~158 locations). It is NOT available from AMeDAS (~1,300 stations).

**Station list source:** obs_stations.xlsx (available via JMA or https://washitake.com/weather/amedas/obs_stations.md)

**Cloud cover scale:** 0-10 (tenths). 0=clear sky, 10=completely overcast.

**CSV format note:**
- First 5 rows are header/metadata
- Row 6+ is actual data
- Select "CSVファイルのデータ仕様はすべて数値で格納" for numeric-only output

---

## Column Definitions: honhyo (本票, Main Record)

Column index is 1-based per the NPA file definition document.

| Col | Column Name (Japanese) | Internal Name | Description |
|-----|------------------------|---------------|-------------|
| 2 | 都道府県コード | pref_code | Prefecture code 01-47 |
| 3 | 警察署等コード | station_code | Police station code |
| 4 | 本票番号 | record_no | Main record number (join key) |
| 5 | 事故内容 | accident_severity | 1=fatality, 2=serious injury, 3=minor injury |
| 6 | 死者数 | fatality_count | Number of fatalities |
| 7 | 負傷者数 | injury_count | Number of injuries |
| 12 | 発生年 | occur_year | Year of occurrence |
| 13 | 発生月 | occur_month | Month |
| 14 | 発生日 | occur_day | Day |
| 15 | 発生時 | occur_hour | Hour (0-23) |
| 16 | 発生分 | occur_minute | Minute (0-59) |
| 17 | 昼夜 | daynight_code | Day/night code (see below) |
| 18 | 天候 | weather_code | Weather code (see below) |
| 34 | 事故類型 | accident_type_code | Accident type code (see below) |
| 37 | 当事者種別（当事者Ａ） | party_type_a | Party A vehicle/person type code |
| 38 | 当事者種別（当事者Ｂ） | party_type_b | Party B vehicle/person type code |
| 55 | 地点　緯度（北緯） | lat_raw | Latitude: 9-digit packed DMS integer |
| 56 | 地点　経度（東経） | lon_raw | Longitude: 10-digit packed DMS integer |
| 57 | 曜日（発生年月日） | weekday_code | Day of week (1=Mon, 7=Sun) |
| 58 | 祝日（発生年月日） | is_holiday | Holiday flag (1=holiday, 0=not) |

**Note on column names:** NPA CSVs use full-width spaces (U+3000) in some column names, e.g., "地点　緯度（北緯）" with a full-width space. `02_parse_npa.py` normalizes these.

---

## Code Tables

### 昼夜 (Day/Night) Codes — verified from 2023 data

| Code | Meaning | Internal Label |
|------|---------|----------------|
| 11 | 昼-明 | daytime |
| 12 | 昼-昼間 | daytime |
| 13 | 昼-暮 | daytime |
| 21 | 夜-薄暮 | dusk |
| 22 | 夜-夜間(照明あり) | night |
| 23 | 夜-夜間(照明なし) | night_dark |

### 天候 (Weather) Codes — verified from 2023 data

| Code | Meaning | Internal Label |
|------|---------|----------------|
| 1 | 晴 (clear) | clear |
| 2 | 曇 (cloudy) | cloudy |
| 3 | 雨 (rain) | rain |
| 4 | 雪 (snow) | snow |
| 5 | 霧 (fog) | fog |

Note: code 6 (other) does not appear in 2023 data.

### 事故類型 (Accident Type) Codes — verified from 2023 data

| Code | Meaning | accident_category |
|------|---------|-------------------|
| 1 | 人対車両 (vehicle vs pedestrian) | pedestrian / bicycle |
| 21 | 車両相互 (vehicle vs vehicle) | car_car / motorcycle |
| 41 | 車両単独 (single vehicle) | single |
| 61 | 列車 (train crossing) | train |

Note: codes are simple integers (1, 21, 41, 61), NOT 4-digit (01xx).

### 当事者種別 (Party Type) Codes — verified from 2023 data

Full code table: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/koudohyou/koudohyou.html

| Code | Meaning | Used for category | 2023 count (A) |
|------|---------|-------------------|--------|
| 0 | 不明 | — | 1 |
| 1 | 大型乗用 | car_car | 1,412 |
| 2 | マイクロバス | car_car | 514 |
| 3 | 普通乗用車 | car_car | 174,724 |
| 4 | 軽乗用車 | car_car | 61,472 |
| 5 | 特殊車 | — | 146 |
| 7 | 緊急車 | — | 103 |
| 11-14,17 | 貨物車各種 | truck | ~45K |
| 21-24 | 軽貨物各種 | truck | ~200 |
| 31-36 | 二輪車 (motorcycle/moped) | motorcycle | ~9K |
| 51 | 自転車 (bicycle) | bicycle | 12,700 |
| 52 | 電動アシスト自転車 | bicycle | 818 |
| 61 | 歩行者 (pedestrian) | pedestrian | 1,483 |
| 75-76 | その他 | — | 15 |

---

## Coordinate Conversion: DMS Integer to Decimal Degrees

NPA stores coordinates as packed degree-minute-second integers:
- Latitude: 9 digits (ddmmss.sss * 1000, where dd=degrees, mm=minutes, ss.sss=seconds)
- Longitude: 10 digits (dddmmss.sss * 1000)

**Algorithm:**
```python
def dms_int_to_decimal(dms_int: int) -> float:
    degree = dms_int // 10_000_000
    minute = (dms_int % 10_000_000) // 100_000
    second = (dms_int % 100_000) / 1000.0
    return degree + minute / 60.0 + second / 3600.0
```

**Example:** 333440727 -> degree=33, minute=34, second=40.727 -> 33.578535 degrees N

**Japan bounding box for validation:** 24-46N, 122-146E

**Source:** https://zenn.dev/inada/articles/cb9454fa6545bc

---

## Join Key (honhyo + hojuhyo)

Composite key: `pref_code` (2 digits) + `station_code` (3 digits) + `record_no`

Relationship:
- honhyo : hojuhyo = 1 : N (one accident, multiple parties)
- honhyo : kosokuhyo (高速票) = 1 : 0-1 (expressway supplement, optional)

---

## Derived Variables

### accident_category

Derived from `accident_type_code` + `party_type_a`/`party_type_b`:

| Category | Condition |
|----------|-----------|
| pedestrian | type=01xx AND party A or B is code 61 (歩行者) |
| bicycle | type=01xx AND party A or B is code 51-52 (自転車) |
| motorcycle | type=21xx AND party A or B is code 31-36 (二輪車) |
| car_car | type=21xx AND no motorcycle involved |
| single | type=41xx |
| train | type=61xx |

### effective_moonlight

```
effective_moonlight = moon_illumination * max(0, sin(moon_altitude_rad)) * (1 - cloud_cover/10)
```

- Range: 0.0 to 1.0
- 0 when moon is below horizon, sky is fully overcast, or new moon
- 1 when full moon is directly overhead with clear sky
- cloud_cover is JMA 0-10 scale

---

## File Structure

```
data/
  raw/
    npa/
      {year}/
        honhyo_{year}.csv       # main record, Shift_JIS, ~60MB/year
        hojuhyo_{year}.csv      # supplementary record, ~3MB/year
    jma/
      jma_cloud_cover_daily.parquet   # cloud cover after processing
  processed/
    accidents_clean.parquet     # after 02_parse_npa.py: parsed + coordinate-converted
    accidents_lunar.parquet     # after 03_lunar_calc.py: + lunar variables
    accidents_analysis.parquet  # after 04_merge_weather.py: + weather + effective_moonlight

src/
  01_download_npa.py    # download NPA CSVs
  02_parse_npa.py       # parse, clean, derive categories
  03_lunar_calc.py      # PyEphem lunar variables
  04_merge_weather.py   # JMA weather merge + effective_moonlight
```

---

## PyEphem Notes

- `ephem.Moon(observer)` gives moon position at observer's time/location
- `moon.moon_phase` gives illumination fraction (0.0-1.0)
- `moon.alt` gives altitude in radians; convert: `math.degrees(moon.alt)`
- Use `ephem.previous_new_moon(date)` to compute moon age
- Set `obs.pressure = 0` to disable atmospheric refraction for consistency across studies
- All times in PyEphem are UTC; NPA times are JST (UTC+9), convert before passing to PyEphem

---

## Known Issues / TODOs

1. **Column name verification**: Run `python 02_parse_npa.py --inspect-only` on a downloaded CSV to verify exact Japanese column names match the rename mapping in `02_parse_npa.py`.
2. **Party type codes**: The full party type code list needs verification from the NPA code table CSV. Current codes 03/04/11-12/21-22 for "car" may be incomplete.
3. **JMA bulk download**: The automated JMA download in `04_merge_weather.py` is a stub. Manual download or session-based scraping is required for cloud cover data.
4. **Station list completeness**: Only ~50 major stations are hardcoded in `04_merge_weather.py`. Full list of ~158 cloud-cover-observing stations should be loaded from obs_stations.xlsx.
5. **COVID-19 years**: 2020-2021 accident patterns may be anomalous due to reduced traffic. Include year fixed effects; consider sensitivity analysis excluding these years.
