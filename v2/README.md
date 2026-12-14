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
- JMA daily weather summaries for the night (18:00-06:00) at 48 stations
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
`results/table1.md` to `table3.md` and `results/figure1.png` from that file,
and `paper/build.py` writes the manuscript and its PDF with the numbers from that file.

## What the analysis does

- A night runs from 09:00 to 09:00 JST. Only accidents coded as night proper (昼夜 22) are counted.
- Full moon: illuminated fraction at 21:00 JST of the night's date of 0.98 or more (geocentric).
- Main analysis: nightly national counts, conditional Poisson regression with strata of
  year x month x weekday, separate marks for public holidays and days before a holiday,
  standard errors clustered by lunar cycle (nights from one new moon to the next; cluster-robust
  sandwich times G/(G-1), t with G-1 degrees of freedom). The cloud analysis uses the same standard errors.
- Cloud cover from the night summary text (`cloud.py`, values in `config.py`): the base values and
  weights of the first version. The text is split at 後一時 and 後時々 (weights of 一時 and 時々), then
  at 後 (then), then at 一時 and 時々; each part takes the value of the first known word in it, so other
  words beside a known word are ignored, and a part with no known word makes the whole text empty.
  Notes such as 「、雷を伴う」 are dropped before reading. Empty texts are counted in `results.json`.
- Cloud analysis: each accident is given the night summary of its nearest station; counts
  per station and night, strata of station x year x month x weekday, full moon x (cloud > 7 tenths).
- Sensitivity analyses: without 2020-2021; negative binomial for the main analysis;
  accidents within 30 km of their station for the cloud analysis.
