# PLAN: Full Moon and Traffic Accidents in Japan

## Background

"Full moon nights increase accidents" is a widely held belief worldwide. However, prior research is split:
- Onozuka 2018 (Japan, N=842,554): Emergency ambulance transport RR=1.042 on full moon nights
- Tyndall 2025 (USA, N=193,000): Nighttime pedestrian fatalities DECREASE by 5% on full moon nights (17% on clear nights)

This contradiction has not been resolved. The key gap: no study has simultaneously controlled for weather (cloud cover), accident type, and time of day. Japan's National Police Agency open data (2019-2024, ~1.8M individual accident records with weather, day/night, accident type, age, lat/lon) combined with JMA surface meteorological observation data (cloud cover from ~155 stations) provides the ideal dataset to resolve this.

## Goals

1. Resolve the Onozuka-Tyndall contradiction by showing that the lunar effect reverses by accident type
2. Introduce "effective moonlight" (illumination x altitude x cloud cover) as a continuous exposure variable
3. Produce a preprint-ready manuscript for submission to an accident/injury epidemiology journal

## Non-Goals

- Proving or disproving a biological mechanism for lunar effects
- Analyzing pre-2019 data (not available in open data format)
- ITARDA detailed data (paid access)

## Test Strategy

- Phase 1: Data completeness checks (missing values, coordinate validity, date range coverage)
- Phase 2: Replication of Onozuka 2018's main finding as internal validation
- Phase 3: Pre-registration of primary analysis before running models
- Each phase produces a checkpoint commit with reproducible results

---

### Phase 0: Benchmark Literature Collection (parallel with Phase 1) ✅
- [x] Collect PDFs of 8 core papers (Onozuka 2018, Tyndall 2025, Redelmeier 2017, Chambat 2021, Cerri 2023, Rotton & Kelly 1985 meta, Iio & Lord 2024, Windsperger 2026)
- [x] Read and summarize each in LITERATURE.md (data, methods, results, limitations)
- [x] Create citation map for Introduction (which paper cited in which paragraph)
- [x] Identify the exact statistical methods to replicate/extend

**Self-contained brief:** Download and systematically review 8 key papers on lunar effects (traffic accidents, births, wildlife). Record methods, sample sizes, effect sizes, and limitations. Build citation map for manuscript Introduction.

### Phase 1: Data Acquisition & Preprocessing ✅
- [x] Download NPA open data (honhyo + hojuhyo) for 2019-2024 (6 years)
- [x] Parse CSV (Shift_JIS), convert date/time to datetime, lat/lon to decimal degrees
- [x] Download JMA surface observation data (cloud cover, daily) for 50 stations (天気概況→雲量変換)
- [x] Compute lunar variables for each accident: moon phase, illumination %, altitude, moonrise/set (PyEphem)
- [x] Match each accident to nearest JMA station (BallTree haversine)
- [x] Compute effective moonlight = illumination x sin(altitude) x (1 - cloud_cover/10)
- [x] Create derived variables: accident category (pedestrian/bicycle/motorcycle/car-car/single), weekday/holiday
- [x] Data quality report: 1,884,793 records, JMA cloud cover 96% match rate

**Self-contained brief:** Download 6 years of NPA accident data (~1.8M records) and JMA weather data (~155 stations). Parse, clean, compute lunar variables (PyEphem), match accidents to nearest weather station, compute effective moonlight. Output: analysis-ready Parquet file.

### Phase 2: Exploratory Data Analysis ✅
- [x] Descriptive statistics table (N by year, accident type, day/night, weather)
- [x] Accident count by moon phase (8-bin) stratified by accident type (all hours + nighttime)
- [x] Replication check: Onozuka 2018 (Full/Overall=0.993, non-replicated)
- [x] Identify potential confounders: weekday/holiday effect, seasonal pattern, year trend
- [x] Clear vs cloudy night stratification (**key finding: +8-12% on clear full moon nights**)
- [x] Effective moonlight dose-response curve
- [x] Cloud cover data quality summary (JMA-NPA correlation r=0.486)

**Self-contained brief:** Produce descriptive statistics and exploratory visualizations. Key goal: visually confirm whether accident type reversal pattern exists. Replicate Onozuka 2018 as internal validation. Output: EDA notebook + figures.

### Phase 3: Statistical Modeling ✅
- [x] Primary model: Case-crossover (conditional Poisson, Armstrong 2014) with time-stratified strata (year × month × weekday)
  - 5 models: M1 unadjusted, M2 adjusted, M3 interaction, M4 continuous EML, M5 binary
  - Overall full moon RR=0.990 [0.976, 1.004], p=0.165 (no significant effect)
- [x] Secondary model: Negative binomial regression (Tyndall approach) — RR=0.982, p=0.826
- [x] Subgroup analyses:
  - [x] By accident type (5 categories): no significant full moon effect in any category
  - [x] By age group (65+ vs <65): no significant effect
  - [x] By cloud cover: **KEY FINDING** — cloud ≤7: RR=1.061, p<0.001; cloud >7: RR=0.920, p<0.001
  - [x] Category × weather (5 × 2 = 10 models)
  - Not done: urban/rural (no urbanization variable), Supermoon (no orbital data)
- [x] Sensitivity analyses:
  - [x] Distance threshold (10/30/50km): all non-significant, robust
  - [x] COVID exclusion (2020-2021): RR=0.994, robust
  - [x] Cloud threshold dose-response (≤5/6/7/8): threshold effect at cloud ≤7
  - [x] NPA vs JMA cloud cover: RR=0.996, consistent
  - Not done: twilight definitions, rain/snow exclusion (lower priority)
- [x] Results tables (CSV) and forest plots (PNG)

**Key findings:**
1. Overall: no full moon effect (replicates null literature, contradicts Onozuka 2018)
2. Cloud cover threshold effect: clear-moderate nights (≤7) → +6.1%, very cloudy (>7) → -8.0%
3. Effective moonlight (continuous): marginal protective effect RR=0.947, p=0.035
4. M3 linear interaction non-significant — the effect is nonlinear (threshold-type)

**Self-contained brief:** Case-crossover (conditional Poisson) and negative binomial regression completed. 343K night accidents, 2192 dates, 504 strata. No overall full moon effect, but cloud cover threshold analysis reveals bidirectional effect: +6% on moderate-clear nights vs -8% on very cloudy nights. Results robust to distance, COVID, cloud source. Output: output/results/ (CSVs + forest plots).

### Phase 4: Manuscript Writing
- [ ] Title + Abstract (structured: Background, Methods, Results, Conclusions)
- [ ] Introduction: lunar belief prevalence -> prior evidence split -> gap -> our contribution
- [ ] Methods: data sources, variable definitions, statistical approach, sensitivity analyses
- [ ] Results: descriptive -> primary analysis -> subgroups -> sensitivity
- [ ] Discussion: resolution of Onozuka-Tyndall contradiction, moonlight visibility mechanism, public health implications (elderly pedestrians at night), limitations
- [ ] Tables: Table 1 (descriptive), Table 2 (primary results by accident type), Table 3 (subgroup analyses)
- [ ] Figures: Fig 1 (accident count by moon phase x accident type), Fig 2 (dose-response curve: effective moonlight vs RR), Fig 3 (forest plot of subgroups)
- [ ] References (target: 25-35)
- [ ] Supplementary materials

**Self-contained brief:** Write complete manuscript following target journal's format. Core narrative: the lunar effect on accidents reverses by type (visibility mechanism). Include 3 tables, 3 figures, 25-35 references. Output: manuscript.md + figures.

### Phase 5: Review & Submission
- [ ] Asura-Monju review (R1): structural and methodological issues
- [ ] Address R1 findings
- [ ] GPT peer review simulation -> Monju verification
- [ ] Asura-Monju review (R2): final check
- [ ] GitHub repository setup (rehabilitation-collaboration/fullmoon-accident)
- [ ] Create submission-ready files (PDF, cover letter)
- [ ] Submit to target journal/preprint server

**Self-contained brief:** Multi-round review using Asura-Monju system + GPT simulation. Fix all findings. Prepare GitHub repo and submission package. Output: submission-ready manuscript.

---

## Target Journal Candidates

| Journal | IF | Fit | Notes |
|---------|-----|-----|-------|
| Injury Prevention (BMJ) | 3.2 | High | Epidemiology of injury, accepts ecological studies |
| Accident Analysis & Prevention | 5.9 | High | Premier traffic safety journal |
| BMJ (Christmas issue) | 93.6 | Medium | Publishes quirky/humorous research annually |
| Journal of Safety Research | 4.1 | Medium | Broad safety scope |
| PLOS ONE | 3.7 | Fallback | Broad scope, high acceptance rate |

## Risks / Trade-offs

1. **NPA data only covers 2019-2024**: COVID-19 (2020-2021) may distort traffic patterns. Mitigation: include year fixed effects, sensitivity analysis excluding 2020-2021.
2. **Weather station coverage**: 155 stations may not cover rural accidents well. Mitigation: sensitivity analysis with distance threshold.
3. **"Null result" risk**: If no accident type reversal is found, the paper becomes a confirmatory null study. Still publishable but less impactful. Mitigation: the effective moonlight methodology is novel regardless of the result.
4. **Confound with artificial lighting**: Urban areas have street lights that wash out moonlight. Mitigation: urban/rural subgroup analysis.
