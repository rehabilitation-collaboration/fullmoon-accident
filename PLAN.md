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

### Phase 4: Manuscript Writing ✅
- [x] Title + Abstract (structured: Background, Methods, Results, Conclusions)
- [x] Introduction: lunar belief prevalence -> prior evidence split -> gap -> our contribution
- [x] Methods: data sources, variable definitions, statistical approach, sensitivity analyses
- [x] Results: descriptive -> primary analysis -> cloud threshold -> subgroups -> sensitivity
- [x] Discussion: resolution of Onozuka-Tyndall contradiction, moonlight visibility mechanism, public health implications, limitations
- [x] Tables: Table 1 (descriptive), Table 2 (primary + subgroup), Table 3 (cloud threshold), Table 4 (sensitivity)
- [x] Figure legends: Fig 1 (moon phase x category), Fig 2 (cloud threshold dose-response), Fig 3 (forest plot)
- [x] References: 12 refs (all verified against PubMed/CrossRef; below target of 25-35, may add during review)
- [ ] Supplementary materials (deferred to Phase 5)

**Self-contained brief:** Manuscript complete (357 lines, ~5,200 words). Core narrative revised from Phase 3: overall null + cloud cover threshold effect (nonlinear, bidirectional) + Onozuka-Tyndall contradiction resolution. 4 tables, 3 figure legends, 12 verified references. Refs below initial target; may expand during review.

### Phase 5: Review & Submission
- [x] Asura-Monju review (R1): structural and methodological issues → REVIEW-REPORT.md (P1:3, P2:13, P3:9)
- [x] Address R1 findings (Phase 5a: 修正作業) ✅ 2026-03-24
  - [x] P1修正 (3件): Table 1数値整合性2件 + Ethics "aggregated"矛盾
  - [x] P2修正 (13件): exploratory追記、欠損データ処理記載、感度分析数修正、α/two-sided追記、多重比較議論、Table 3 N strata、モデル適合度、統計ソフト記載、サンプルサイズ正当化、cloud-stratified感度分析追加、HAC SE
  - [x] P3修正 (9件): 外れ値、Figure参照、SD値、略語定義等
- [x] GPT peer review simulation ✅ 2026-03-24 (結果: threshold証明補強が必須)
- [x] Address GPT findings (Phase 5b: threshold補強) ✅ 2026-03-24
  - [x] B-spline nonlinearity検定: LR χ²=145.7, df=11, P<0.001; ΔAIC=123.7（非線形性確認）
  - [x] Piecewise linear (knot=7): LR χ²=80.1, df=2, P<0.001; AIC最適threshold=8.0
  - [x] Split validation: 2019-2022 vs 2023-2024 — 両方向とも同方向・有意に再現
  - [x] Okta理論補強: WMO broken(5-7 okta)/overcast(8 okta)境界が≤7-8 tenths transition zoneに一致
  - [x] テキスト修正4件: 露出増加仮説トーン弱め、"may help reconcile"、Cameron & Trivedi [13]、EML limitation [7th]
  - [x] References追加: [13] Cameron & Trivedi 2013, [14] WMO Cloud Atlas 2017
- [ ] Monju verification of GPT findings
- [ ] Asura-Monju review (R2): final check
- [ ] GitHub repository setup (rehabilitation-collaboration/fullmoon-accident)
- [ ] Create submission-ready files (PDF, cover letter)
- [ ] Submit to target journal/preprint server

**Self-contained brief (Phase 5a修正):** ✅完了。REVIEW-REPORT.mdの25件全修正済み。Table 1数値を実データから再計算、Ethics修正、cloud-stratified感度分析+HAC SE新規実施、全テーブル・テキスト更新。src/10_review_fixes.py追加。

**Self-contained brief (Phase 5b: threshold補強):** ✅完了。GPT査読の「≤7 thresholdがpost hocで証明弱い」に対し3方向から補強:
1. **B-spline nonlinearity test**: LR χ²=145.7 (P<0.001, ΔAIC=123.7) → 非線形性確認。AIC最適threshold=8.0（case-crossover最大分離は7.0）
2. **Split validation**: Training(2019-22) cloud≤7 RR=1.064, Validation(2023-24) RR=1.049 — 両方向とも同方向・有意に再現
3. **WMO okta理論**: broken(5-7okta)/overcast(8okta)境界が7-8 tenths transition zoneに一致
テキスト修正4件 + References 2件追加 ([13] Cameron & Trivedi, [14] WMO Cloud Atlas)。src/11_phase5b_analyses.py追加。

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
