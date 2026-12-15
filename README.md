# Full Moon and Nighttime Traffic Accidents in Japan

> **Retracted and replaced (December 2026).** The first version of this paper (SSRN 7157582) had errors that changed its main conclusion and is retracted. The replacement, its code and all its numbers are in [`v2/`](v2/README.md); every corrected item is listed in [`CORRECTIONS.md`](CORRECTIONS.md). The first version as posted is kept under the tag `v1.0-as-posted`.
>
> Everything below this notice, and the files outside `v2/` other than `CORRECTIONS.md`, belong to the first version and are kept unchanged for the record, including its errors (for example the cloud cover source and the citation below).


**A Cloud Cover Threshold Effect Revealed by 1.88 Million Police Records**

## Overview

This repository contains the analysis code and manuscript for a study examining the association between full moon nights and traffic accident frequency in Japan, with a focus on cloud cover as an effect modifier.

### Key Findings

- **Overall**: No significant full moon effect (RR=0.990, 95% CI 0.976–1.004)
- **Clear-to-moderate skies** (cloud cover ≤7 tenths): **+6.1%** increase in accidents (RR=1.061, P<0.001)
- **Heavily overcast skies** (cloud cover >7 tenths): **−8.0%** decrease in accidents (RR=0.920, P<0.001)
- The bidirectional threshold effect was confirmed by B-spline nonlinearity testing, split-half temporal validation, and multiple sensitivity analyses

## Data Sources

- **Traffic accidents**: [National Police Agency of Japan Open Data](https://www.npa.go.jp/publications/statistics/koutsuu/opendata/index_opendata.html) (2019–2024; 1,884,793 records)
- **Cloud cover**: [Japan Meteorological Agency](https://www.data.jma.go.jp/gmd/risk/obsdl/) (50 surface stations, daily observations)
- **Lunar variables**: Computed via [PyEphem](https://rhodesmill.org/pyephem/) (v4.2.1)

## Repository Structure

```
├── manuscript.md          # Full manuscript (medRxiv preprint)
├── LITERATURE.md          # Literature review (8 benchmark papers)
├── PLAN.md                # Analysis plan
├── src/                   # Analysis pipeline (Python)
│   ├── 01_download_npa.py
│   ├── 02_parse_npa.py
│   ├── 03_lunar_calc.py
│   ├── 04_merge_weather.py
│   ├── 05_eda.py
│   ├── 06_scrape_jma_cloud.py
│   ├── 07_integrate_cloud.py
│   ├── 08_case_crossover.py
│   ├── 09_sensitivity.py
│   ├── 10_review_fixes.py
│   └── 11_phase5b_analyses.py
├── data/                  # Not included (see Data Sources above)
└── output/                # Not included (regenerable from src/)
```

## Reproducing the Analysis

### Requirements

- Python 3.14+
- pandas, numpy, statsmodels, scipy, pyephem, scikit-learn, patsy, weasyprint, markdown

### Steps

1. Run scripts `01_download_npa.py` through `11_phase5b_analyses.py` in order
2. Each script reads from `data/` and writes to `data/processed/` or `output/`
3. The final manuscript PDF can be generated from `manuscript.md` using weasyprint

## Statistical Methods

- **Design**: Time-stratified case-crossover with conditional Poisson regression
- **Primary model**: Binary full moon indicator, adjusted for cloud cover and holidays
- **Sensitivity analyses**: Distance thresholds, COVID-19 exclusion, alternative cloud sources, negative binomial, split-half validation
- **Nonlinearity testing**: B-spline interaction, piecewise linear, AIC threshold scanning

## Citation

> Shirai M. Full Moon and Nighttime Traffic Accidents in Japan: A Cloud Cover Threshold Effect Revealed by 1.88 Million Police Records. *medRxiv* (2026). doi: [pending]

## License

This work is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Author

**Mizuki Shirai, MHS**
Specified Nonprofit Corporation Rehabilitation Collaboration, Suita, Osaka, Japan
