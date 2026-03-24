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

### Phase 0: Benchmark Literature Collection (parallel with Phase 1)
- [ ] Collect PDFs of 8 core papers (Onozuka 2018, Tyndall 2025, Redelmeier 2017, Chambat 2021, Cerri 2023, Rotton & Kelly 1985 meta, Iio & Lord 2024, Windsperger 2026)
- [ ] Read and summarize each in LITERATURE.md (data, methods, results, limitations)
- [ ] Create citation map for Introduction (which paper cited in which paragraph)
- [ ] Identify the exact statistical methods to replicate/extend

**Self-contained brief:** Download and systematically review 8 key papers on lunar effects (traffic accidents, births, wildlife). Record methods, sample sizes, effect sizes, and limitations. Build citation map for manuscript Introduction.

### Phase 1: Data Acquisition & Preprocessing
- [ ] Download NPA open data (honhyo + hojuhyo) for 2019-2024 (6 years)
- [ ] Parse CSV (Shift_JIS), convert date/time to datetime, lat/lon to decimal degrees
- [ ] Download JMA surface observation data (cloud cover, daily) for ~155 stations
- [ ] Compute lunar variables for each accident: moon phase, illumination %, altitude, moonrise/set (PyEphem)
- [ ] Match each accident to nearest JMA station (BallTree haversine)
- [ ] Compute effective moonlight = illumination x sin(altitude) x (1 - cloud_cover/10)
- [ ] Create derived variables: accident category (pedestrian/bicycle/motorcycle/car-car/single), age group, urban/rural (from municipality code), weekday/holiday
- [ ] Data quality report: N records, missing rate per variable, coordinate validity, temporal coverage

**Self-contained brief:** Download 6 years of NPA accident data (~1.8M records) and JMA weather data (~155 stations). Parse, clean, compute lunar variables (PyEphem), match accidents to nearest weather station, compute effective moonlight. Output: analysis-ready Parquet file.

### Phase 2: Exploratory Data Analysis
- [ ] Descriptive statistics table (N by year, accident type, day/night, weather, age group)
- [ ] Daily accident count time series with moon phase overlay
- [ ] Accident count by moon phase (8-bin) stratified by accident type — visual check for reversal
- [ ] Effective moonlight distribution: histogram, correlation with cloud cover
- [ ] Replication check: reproduce Onozuka 2018's main finding (overall RR on full moon nights) as validation
- [ ] Identify potential confounders: weekday/holiday effect, seasonal pattern, year trend

**Self-contained brief:** Produce descriptive statistics and exploratory visualizations. Key goal: visually confirm whether accident type reversal pattern exists. Replicate Onozuka 2018 as internal validation. Output: EDA notebook + figures.

### Phase 3: Statistical Modeling
- [ ] Primary model: Case-crossover design (time-stratified) with conditional logistic regression
  - Exposure: effective moonlight (continuous) + moon phase (categorical, 8-bin)
  - Outcome: accident occurrence (stratified by type: pedestrian / bicycle / motorcycle / car-car / single)
  - Covariates: weather category, weekday/holiday, temperature (if available)
  - Stratification: same weekday within same month (Onozuka 2018 approach)
- [ ] Secondary model: Negative binomial regression on daily counts (Tyndall 2025 approach)
- [ ] Subgroup analyses:
  - [ ] By accident type (primary hypothesis: pedestrian decreases, car-car increases)
  - [ ] By age group (65+ vs <65, extending Onozuka's 40+ finding)
  - [ ] By urban/rural (moonlight effect stronger in rural = less artificial light)
  - [ ] By cloud cover (clear nights vs overcast as natural experiment)
  - [ ] Supermoon vs normal full moon (extending Redelmeier 2017)
- [ ] Sensitivity analyses:
  - [ ] Moon phase as continuous (illumination %) vs categorical (8-bin)
  - [ ] Different day/night definitions (astronomical twilight vs NPA's 6-category)
  - [ ] Excluding rain/snow/fog nights
  - [ ] Varying the nearest-station distance threshold (10km, 30km, 50km)
- [ ] Effect size table with 95% CI for all subgroups
- [ ] Model diagnostics: overdispersion, residual patterns, influential observations

**Self-contained brief:** Run case-crossover analysis (primary) and negative binomial regression (secondary). Test the core hypothesis: accident type reversal (pedestrian down, car-car up). Subgroups by age, urban/rural, cloud cover, supermoon. Output: results tables + forest plots.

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
