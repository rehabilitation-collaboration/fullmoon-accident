# v2: re-analysis for the replacement of the posted paper

The first posted version of this paper had errors that changed its main conclusion
(see the notice at the top of the repository README). This folder holds the new
analysis. The scripts in `src/` are the original ones and are kept unchanged for the record.

## Inputs

- National Police Agency open data on traffic accidents, main records (`honhyo_<year>.csv`)
  for 2019 to 2025. All seven files are read because accidents reported late appear in
  the next year's file; nights are then taken by accident date (2019-01-01 to 2024-12-31).
  `src/01_download_npa.py` downloads 2019-2024; the 2025 file is
  https://www.npa.go.jp/publications/statistics/koutsuu/opendata/2025/honhyo_2025.csv
  (linked from that year's opendata page; downloaded on 2026-12-14). Save it as
  `data/raw/npa/2025/honhyo_2025.csv`.
- JMA daily weather summaries for the night (18:00-06:00) at 48 stations, from the daily data pages
  https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php
  (`data/raw/jma/cloud_<station>.parquet`, made by `src/06_scrape_jma_cloud.py`).
- Station coordinates: `stations.tsv` (copied from `src/07_integrate_cloud.py`).

The SHA-256 of every input file used is written to `results/results.json`.

## Run

From the repository root, with Python 3.14.3 and the packages in `v2/requirements.txt`
(the versions that ran this analysis):

```
python -I v2/tests/test_core.py
python -I v2/run.py --raw data/raw
python -I v2/report.py
python -I v2/paper/build.py
```

`run.py` writes every number to `results/results.json`; `report.py` makes
`results/table1.md`, `results/table2.md` and `results/figure1.png` from that file, and `results/table3.md` and
`results/table4.md` from the settings and the record of changes,
and `paper/build.py` writes the manuscript and its PDF with the numbers from that file.

## What the analysis does

- A night runs from 09:00 to 09:00 JST. Only accidents coded as night proper (昼夜 22) are counted.
- Full moon: illuminated fraction at 21:00 JST of the night's date of 0.98 or more (geocentric).
- Main analysis: nightly national counts, conditional Poisson regression with strata of
  year x month x weekday, separate marks for public holidays and days before a holiday,
  standard errors clustered by lunar cycle (nights from one new moon to the next; cluster-robust
  sandwich times G/(G-1), t with G-1 degrees of freedom). The cloud analysis uses the same standard errors.
- Cloud cover from the night summary text: `cloud.text_to_cloud`, with the values and
  weights of the first version in `config.py` (`CLOUD_BASE`, `CLOUD_PRECIP_WORDS`, `CLOUD_SEPARATORS`).
  Unlike the first version, a text is split at every separator.
  Separators are tried in the order 後一時, 後時々, 後, 一時, 時々. Each part takes the value of the
  first word found in it, checked in the order 快晴, 薄曇, 晴, 曇 and then the words of
  `CLOUD_PRECIP_WORDS`; a part with none of them makes the whole text empty. Notes after 「、」 are
  dropped first. Empty texts are counted in `results.json`.
- Cloud analysis: each accident is given the night summary of its nearest station; counts
  per station and night, strata of station x year x month x weekday, full moon x (cloud > 7 tenths).
- Police weather at the scene (天候 1 = fine 晴, other codes = other): two rows per night, strata of
  weather group x year x month x weekday, full moon x other and the two holiday marks; same clustered standard errors.
- Also written to `results.json` and Table 2, for every conditional Poisson estimate: P with
  standard errors scaled by the Pearson dispersion (model covariance times the dispersion, normal
  distribution; the planned ones for the main and cloud models, `planned_se` in the file) and,
  for the cloud and police-weather models, P with standard errors clustered by night (t on the
  number of nights minus 1).
- Sensitivity analyses: without 2020-2021; negative binomial for the main analysis;
  accidents within 30 km of their station for the cloud analysis.
