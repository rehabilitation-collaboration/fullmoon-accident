# Full Moon and Nighttime Traffic Accidents in Japan: A Cloud Cover Threshold Effect Revealed by 1.88 Million Police Records

**Running title:** Full moon, cloud cover, and traffic accidents in Japan

**Mizuki Shirai, MHS**

Specified Nonprofit Corporation Rehabilitation Collaboration, Suita, Osaka, Japan

**Corresponding author:** Mizuki Shirai, reha-collab@manabu-lab.com

**ORCID:** 0009-0005-3615-0670

## Abstract

**Background:** The belief that full moons increase traffic accidents persists in popular culture, yet the scientific evidence is contradictory. Two recent large-scale studies report opposing findings: a 4% increase in emergency ambulance transport during full moons in Japan versus a 5% decrease in pedestrian fatalities in the United States. A critical gap in the literature is the failure to account for cloud cover, which determines whether moonlight actually reaches the ground.

**Methods:** We conducted a retrospective ecological study using individual-level traffic accident records from the Japanese National Police Agency (2019–2024; N=1,884,793 total; 343,480 nighttime accidents). Lunar variables (illumination, altitude, phase) were computed via PyEphem for each accident's date and location. Cloud cover was obtained from 50 Japan Meteorological Agency surface stations matched to accidents by proximity. A time-stratified case-crossover design with conditional Poisson regression estimated rate ratios (RR) for full moon nights, adjusting for cloud cover and holidays (α=0.05, two-sided). Subgroup analyses examined accident category (pedestrian, bicycle, motorcycle, car-car, single-vehicle), age group, and cloud cover thresholds. Sensitivity analyses assessed robustness to weather station distance, COVID-19 period exclusion, alternative cloud cover sources, and cloud-stratified subgroup stability.

**Results:** Overall, no significant full moon effect was observed (RR=0.990, 95% CI 0.976–1.004; P=0.165). However, exploratory stratification by cloud cover revealed a bidirectional threshold effect: on nights with moderate-to-clear skies (cloud cover ≤7 tenths), full moon was associated with a 6.1% increase in accidents (RR=1.061, 95% CI 1.036–1.086; P<0.001; N=158,104), while on heavily overcast nights (cloud cover >7 tenths), full moon was associated with an 8.0% decrease (RR=0.920, 95% CI 0.899–0.942; P<0.001; N=149,558). This nonlinear threshold effect was not captured by a linear moon phase × cloud cover interaction term (P=0.191) but was confirmed by B-spline nonlinearity testing (likelihood ratio P<0.001; Akaike Information Criterion [AIC] difference 123.7) and replicated in a split-half temporal validation (2019–2022 vs. 2023–2024). No significant full moon effect was found in any accident category or age subgroup without cloud cover stratification. The cloud-stratified findings were robust across all sensitivity analyses, including COVID-19 period exclusion and weather station distance restrictions.

**Conclusions:** The full moon's association with traffic accident frequency depends on whether moonlight reaches the ground. The opposing findings in prior literature are consistent with uncontrolled cloud cover acting as an effect modifier. These results suggest that the net overall null effect masks a genuine moonlight-dependent signal, potentially reconciling the apparent contradiction between previous studies.

**Keywords:** full moon, traffic accidents, cloud cover, case-crossover, moonlight, effect modification, Japan

---

## Introduction

The belief that the full moon influences human behavior and misfortune is among the most persistent cultural convictions worldwide. A landmark meta-analysis of 37 studies found that lunar phase accounts for less than 1% of variance in behaviors classified as "lunacy," including psychiatric admissions, crisis calls, and criminal offenses [1]. Despite this evidence, the full moon effect remains widely endorsed by the public and by health care professionals alike [2].

Traffic safety represents a domain where the lunar effect has a physically plausible mechanism distinct from the behavioral "lunacy" hypothesis: moonlight provides natural illumination that directly affects visibility conditions on roads. Tyndall (2025), exploiting quasi-random variation in moonlight intensity across 193,000 nighttime pedestrian fatalities in the United States over 48 years, demonstrated that full moon nights were associated with approximately 5% fewer pedestrian deaths, with the effect reaching 17% under cloud-free conditions and 39% in rural areas with low artificial lighting [3]. The proposed mechanism is straightforward: moonlight improves driver visibility of pedestrians. Critically, Cerri et al. (2023) demonstrated in a study of 49,259 deer-vehicle collisions in Slovenia that cloud cover substantially modifies the lunar effect on roadkill rates, and that studies failing to account for cloud cover produce inconsistent results [4].

However, other evidence points in the opposite direction. Onozuka et al. (2018), using 842,554 emergency ambulance transports for traffic crashes in Japan, found a 4.2% increase (RR=1.042, 95% CI 1.021–1.063) on full moon nights [5]. Redelmeier and Shafir (2017) reported a 5% increase in motorcycle fatalities on full moon nights across four countries, with a striking 32% increase on supermoon nights [6]. Iio and Lord (2024) found a 45.8% increase in wildlife-vehicle collisions on full moon nights in Texas, while non-wildlife crashes showed no effect [7].

These contradictory findings—full moons associated with fewer pedestrian deaths but more overall traffic incidents—have not been reconciled. A key limitation shared by the positive-association studies is the absence of cloud cover adjustment, compounded by insufficient control for periodic confounders such as weekly and seasonal cycles that can mimic lunar patterns (as demonstrated by Chambat et al. [9], who showed that only after rigorous removal of weekly, seasonal, and holiday confounders does a tiny but significant lunar effect on births emerge—illustrating how raw or poorly detrended data can produce misleading estimates of lunar associations). Onozuka et al. explicitly noted that weather conditions were not accounted for [5]. On any given full moon night, thick cloud cover may completely block moonlight, rendering the "full moon" designation biologically meaningless from an illumination perspective. If cloud cover modifies the lunar effect—as Cerri et al. demonstrated for wildlife collisions—then pooling clear and overcast full moon nights could mask or distort the true relationship.

This study addresses these gaps using the largest individual-level traffic accident dataset to incorporate cloud cover: 1,884,793 police-recorded accidents in Japan (2019–2024) matched to meteorological cloud cover observations from the Japan Meteorological Agency. We test three hypotheses: (1) the overall full moon effect on nighttime traffic accidents is null after appropriate temporal adjustment; (2) cloud cover acts as a nonlinear effect modifier, with the direction and magnitude of the full moon effect depending on whether moonlight reaches the ground; and (3) the Onozuka-Tyndall contradiction can be explained by differential cloud cover adjustment.

---

## Methods

### Study Design

We conducted a retrospective ecological study using a time-stratified case-crossover design to estimate the association between full moon nights and nighttime traffic accident frequency in Japan. The case-crossover design, implemented via conditional Poisson regression [8], inherently controls for time-invariant confounders by comparing each day's accident count to counts on the same weekday within the same month and year.

### Data Sources

#### Traffic accident data

Individual-level traffic accident records were obtained from the Japanese National Police Agency (NPA) open data for 2019–2024 (6 years). The NPA publishes annual datasets containing all police-reported traffic accidents with date, time, location (latitude, longitude), accident category, severity, weather conditions at the scene, and involved party characteristics including age. Records were parsed from Shift_JIS-encoded CSV files and standardized across annual format variations.

The analysis was restricted to nighttime accidents, defined as those classified by police as occurring during "night" or "night (no street lighting)" conditions, excluding "dusk" and "daytime" classifications. This restriction ensures that moonlight could plausibly affect visibility conditions at the time of the accident.

#### Meteorological data

Daily cloud cover observations were obtained from 50 Japan Meteorological Agency (JMA) surface observation stations, selected to provide geographic coverage of major population centers. Cloud cover was derived from the daily weather synopsis text (天気概況) using a standardized mapping: "clear" (快晴) = 0.5, "fine" (晴) = 5.0, "cloudy" (曇) = 9.5, "rain" (雨) = 9.5, "snow" (雪) = 9.5, with intermediate categories mapped accordingly, on a 0–10 tenths scale. Each accident was matched to the nearest JMA station using a Ball Tree algorithm with haversine distance (no maximum distance cutoff in the primary analysis; sensitivity analyses restricted matches to ≤10, ≤30, and ≤50 km). JMA cloud cover data were unavailable for 4.3% of nighttime accident-dates; these were excluded from all cloud-cover-dependent analyses.

#### Lunar variables

Lunar variables were computed for each accident using PyEphem (v4.2.1), a validated astronomical computation library. For each date and geographic location (prefectural centroid), we calculated: moon illumination fraction (0–1), moon altitude in degrees, moon phase label (8-bin classification: new moon, waxing crescent, first quarter, waxing gibbous, full moon, waning gibbous, last quarter, waning crescent), and moon age in days (0–29.5). "Full moon" was defined as nights with moon illumination ≥0.98, consistent with the astronomical definition covering approximately ±1 day around peak illumination.

An "effective moonlight" variable was computed as illumination × sin(altitude) × (1 − cloud cover/10), representing the estimated ground-level moonlight intensity accounting for both astronomical geometry and atmospheric obstruction.

### Statistical Analysis

#### Primary analysis

Time-stratified case-crossover analysis was implemented using conditional Poisson regression [8]. Each unique combination of year, month, and day-of-week defined a stratum, yielding 504 strata over the 6-year study period (6 years × 12 months × 7 weekdays). Within each stratum, the count of nighttime accidents was modeled as a function of moon phase indicators. Five nested models were fitted:

- **M1 (unadjusted):** Moon phase indicators only (8-bin, reference: new moon)
- **M2 (adjusted):** Moon phase indicators + JMA cloud cover + holiday indicator
- **M3 (interaction):** M2 + moon phase × cloud cover interaction terms
- **M4 (continuous):** Effective moonlight (continuous) + cloud cover + holiday
- **M5 (binary):** Full moon indicator (binary) + cloud cover + holiday

The primary outcome was the rate ratio (RR) for full moon nights from M5. RRs compare accident counts on full moon nights versus non-full-moon nights within the same case-crossover strata, adjusted for covariates. Negative binomial regression was fitted as a secondary model to assess sensitivity to the distributional assumption and potential overdispersion. All statistical tests were two-sided with α=0.05.

#### Subgroup analyses

Planned subgroup analyses repeated the M5 model separately for: (a) five accident categories (pedestrian, bicycle, motorcycle, car-car, single-vehicle); (b) two age groups (≥65 years and <65 years); and (c) two weather conditions based on NPA police-reported weather (clear vs. non-clear).

#### Cloud cover threshold analysis

To test for nonlinear effect modification by cloud cover, we conducted exploratory stratified analyses in which the M5 model was refitted separately within cloud cover strata defined by a series of thresholds (cloud cover ≤5, ≤6, ≤7 tenths), and in the complementary stratum (cloud cover >7 tenths). This approach was adopted after the linear interaction term in M3 proved non-significant (P=0.191), suggesting a nonlinear threshold relationship. The nonlinearity of the cloud cover × full moon interaction was formally tested by comparing a Poisson regression with a linear interaction term to one with B-spline interaction terms (knots at 3, 5, 7, 9 tenths, degree 3) using a likelihood ratio test. A piecewise linear model with a knot at 7 tenths was also compared against the linear interaction model. The cloud cover ≤7 threshold was identified through exploratory analysis guided by threshold scanning across 0.5-unit increments; accordingly, this finding should be considered hypothesis-generating rather than confirmatory. To assess internal replicability, a split-half validation was performed: the ≤7 threshold model was fitted on 2019–2022 data and its direction and significance evaluated on independent 2023–2024 data.

Additionally, a 5 × 2 cross-stratification (accident category × cloud cover threshold at ≤7/>7) was performed to examine whether the cloud cover threshold effect varied across accident types.

#### Sensitivity analyses

Seven sensitivity analyses assessed the robustness of the findings:

1. **Distance threshold:** Restricting to accidents within 10 km, 30 km, or 50 km of the nearest JMA station
2. **COVID-19 exclusion:** Excluding 2020–2021 to remove pandemic-related traffic pattern changes
3. **Alternative cloud source:** Using NPA police-estimated cloud cover instead of JMA observations
4. **Negative binomial regression:** Alternative distributional assumption for the count model
5. **Effective moonlight (continuous):** Replacing binary full moon with continuous effective moonlight exposure (M4)
6. **Cloud-stratified robustness:** Repeating the cloud-stratified analysis (≤7/>7 tenths) within each distance threshold and COVID-exclusion subset to confirm the bidirectional finding's stability
7. **Split-half temporal validation:** Fitting the cloud ≤7/>7 model on 2019–2022 data and evaluating replication on independent 2023–2024 data

As this study used the complete population of police-reported accidents (not a sample), no a priori sample size calculation was performed. The precision of effect estimates is reported via 95% confidence interval widths.

### Statistical Software

All analyses were performed using Python 3.14 with pandas 3.0.1, NumPy 2.4.3, statsmodels 0.14.6 (conditional Poisson regression and negative binomial models), SciPy 1.17.1, and PyEphem 4.2.1 (lunar computations). Analysis code is available at the repository listed in Data Availability.

### Ethical Considerations

This study used publicly available individual-level traffic accident records from the Japanese National Police Agency and daily weather observations from the Japan Meteorological Agency. The NPA open data contain no personally identifiable information (no names, addresses, or license plate numbers). Under the Japanese Ethical Guidelines for Medical and Biological Research Involving Human Subjects (2021 revision), research using publicly available data that contain no personally identifiable information does not require ethics committee review (Article 3, Paragraph 1, Item 1). As no human subjects were involved, no institutional review board approval or waiver was sought. This study was conducted in accordance with the principles of the Declaration of Helsinki where applicable to research using aggregate data.

---

## Results

### Descriptive Statistics

Over the 6-year study period (January 2019 to December 2024), 1,884,793 police-reported traffic accidents were recorded in Japan. Of these, 343,480 occurred during nighttime conditions (night or night without street lighting) in the five analysis categories and constituted the analysis sample (Table 1). Nighttime accidents represented 18.2% of all accidents.

Among nighttime accidents, car-car collisions were the most common category (156,414; 45.5%), followed by pedestrian-involved (62,398; 18.2%), bicycle-involved (53,491; 15.6%), motorcycle-involved (53,415; 15.6%), and single-vehicle (17,762; 5.2%) accidents (Figure 1). Fatal accidents accounted for 1.8% of the nighttime sample (N=6,234). The majority of involved persons were aged under 65 (295,476; 86.0%).

The analysis encompassed 2,192 unique dates, including 162 full moon nights (7.4%). On full moon nights, a mean of 155 nighttime accidents occurred per night, compared with 157 on non-full-moon nights—a raw difference attributable in part to systematic temporal patterns controlled for in the case-crossover design.

JMA cloud cover data were available for 95.7% of nighttime accidents (N=328,762). The mean cloud cover was 7.0 tenths (standard deviation [SD] 2.0), reflecting Japan's generally high baseline cloud cover. At the individual accident level, 148,661 accidents (45.2% of those with cloud data) occurred under moderate-to-clear skies (cloud cover ≤7 tenths), while 180,101 (54.8%) occurred under heavily overcast conditions (cloud cover >7 tenths).

### Primary Analysis

No significant association between full moon and nighttime traffic accident frequency was observed in the primary binary model (M5: RR=0.990, 95% CI 0.976–1.004; P=0.165; Table 2; Figure 3a). This result is consistent with a well-powered null finding: the 95% confidence interval excludes decreases larger than 2.4% and increases larger than 0.4%.

In the phase-based models, all moon phases showed reduced accident counts relative to new moon in both the unadjusted model (M1: full moon RR=0.951, 95% CI 0.938–0.964; P<0.001) and the adjusted model (M2: full moon RR=0.954, 95% CI 0.941–0.967; P<0.001). However, this apparent protective effect across all phases likely reflects residual temporal confounding specific to the 8-bin phase categorization rather than a true lunar effect; the binary model (M5), which compares only full moon versus non-full-moon nights within the same strata, eliminates this pattern.

The linear interaction model (M3) showed a non-significant full moon × cloud cover interaction (RR=1.007 per unit cloud cover; 95% CI 0.996–1.018; P=0.191), suggesting that a linear specification is insufficient to capture the cloud cover modification effect.

The continuous effective moonlight model (M4) showed a marginally significant association (RR=0.947, 95% CI 0.900–0.996; P=0.034), suggesting a weak protective effect of higher effective moonlight on accident frequency.

The secondary negative binomial model yielded a similar null result (RR=0.982, 95% CI 0.836–1.153; P=0.826). The M5 conditional Poisson model log-likelihood was −506,171; cloud-stratified models yielded log-likelihoods of −169,612 (cloud ≤7) and −155,426 (cloud >7).

### Cloud Cover Threshold Effect

Stratification by cloud cover revealed a striking bidirectional effect that was completely masked in the overall analysis (Table 3; Figure 2). On nights with moderate-to-clear skies (cloud cover ≤7 tenths), full moon was associated with a significant 6.1% increase in nighttime accidents (RR=1.061, 95% CI 1.036–1.086; P<0.001; N=158,104 accidents over 911 qualifying nights). Conversely, on heavily overcast nights (cloud cover >7 tenths), full moon was associated with a significant 8.0% decrease in accidents (RR=0.920, 95% CI 0.899–0.942; P<0.001; N=149,558).

The dose-response pattern across cloud cover thresholds further supported the nonlinear threshold:

| Cloud cover threshold | Full moon RR | 95% CI | P | N events |
|---|---|---|---|---|
| ≤5 tenths | 1.011 | 0.920–1.111 | 0.820 | 10,777 |
| ≤6 tenths | 1.050 | 1.010–1.091 | 0.013 | 57,272 |
| ≤7 tenths | 1.061 | 1.036–1.086 | <0.001 | 158,104 |
| >7 tenths | 0.920 | 0.899–0.942 | <0.001 | 149,558 |

The small sample size at ≤5 tenths (N=10,777 over only 54 qualifying nights across 25 strata) resulted in insufficient power to detect an effect, while the ≤6 and ≤7 thresholds showed progressively stronger and more significant positive associations.

Formal nonlinearity testing confirmed that the cloud cover × full moon interaction is nonlinear. A B-spline interaction model fitted significantly better than the linear interaction model (likelihood ratio test: χ²=145.7, df=11, P<0.001; ΔAIC=123.7). A piecewise linear model with a knot at 7 tenths also showed significant improvement over the linear model (χ²=80.1, df=2, P<0.001; ΔAIC=76.1). AIC-based threshold scanning identified 8.0 tenths as the optimal piecewise breakpoint in the Poisson generalized linear model (GLM) framework; in the primary case-crossover analysis, the maximum separation between strata RRs occurred at 7.0 tenths (ΔRR=0.140), with the 7.0–8.0 range representing the transition zone. This range corresponds to the meteorological boundary between "broken clouds" (WMO oktas 5–7, or 6.25–8.75 tenths) and "overcast" (okta 8, or 10 tenths) in the World Meteorological Organization (WMO) cloud classification system, representing the physical threshold at which continuous cloud cover begins to fully obstruct moonlight [14]. This is consistent with ground-level illuminance measurements showing that moonlight does not substantially decrease until cloud cover exceeds approximately 90% (≈okta 7–8), at which point illuminance drops by over two orders of magnitude [15].

In a split-half validation, the bidirectional threshold effect replicated across independent time periods. In the training set (2019–2022), cloud ≤7 yielded RR=1.064 (95% CI 1.034–1.095; P<0.001) and cloud >7 yielded RR=0.916 (95% CI 0.890–0.943; P<0.001). In the held-out validation set (2023–2024), both effects were reproduced in the same direction and remained statistically significant: cloud ≤7 RR=1.049 (95% CI 1.008–1.092; P=0.018) and cloud >7 RR=0.929 (95% CI 0.895–0.965; P<0.001).

### Subgroup Analyses

Without cloud cover stratification, no accident category showed a significant full moon effect in the M5 binary model (Table 2): pedestrian RR=1.009 (P=0.608), bicycle RR=0.988 (P=0.523), motorcycle RR=0.983 (P=0.363), car-car RR=0.981 (P=0.073), single-vehicle RR=1.035 (P=0.278). Similarly, neither age subgroup showed a significant effect: ≥65 years RR=0.976 (P=0.215), <65 years RR=0.992 (P=0.315).

In the cross-stratified analysis (accident category × cloud cover ≤7/>7), the cloud cover threshold effect was most pronounced for car-car collisions under cloudy conditions (RR=0.970, 95% CI 0.949–0.992; P=0.007 on cloudy nights), but no accident-specific category showed a reversed pattern under clear skies that was individually statistically significant.

### Sensitivity Analyses

All sensitivity analyses confirmed the robustness of the primary null finding (Table 4):

| Analysis | Full moon RR | 95% CI | P |
|---|---|---|---|
| Primary (M5) | 0.990 | 0.976–1.004 | 0.165 |
| Distance ≤10 km | 0.991 | 0.967–1.015 | 0.441 |
| Distance ≤30 km | 0.992 | 0.976–1.009 | 0.359 |
| Distance ≤50 km | 0.992 | 0.977–1.006 | 0.270 |
| Excluding 2020–2021 | 0.994 | 0.978–1.011 | 0.501 |
| NPA cloud cover | 0.996 | 0.982–1.010 | 0.552 |
| Negative binomial | 0.982 | 0.836–1.153 | 0.826 |

Restricting the sample to accidents within 10, 30, or 50 km of the nearest JMA station did not materially alter the primary result, indicating that cloud cover measurement error due to station distance is unlikely to explain the overall null finding. Excluding the COVID-19 period (2020–2021) yielded near-identical results. Using the NPA police-estimated cloud cover instead of JMA observations produced consistent findings (Figure 3d).

Critically, the cloud-stratified bidirectional effect was robust across all sensitivity analyses. Excluding the COVID-19 period, the cloud ≤7 stratum retained a significant positive association (RR=1.062, 95% CI 1.032–1.092; P<0.001) and the >7 stratum a significant negative association (RR=0.919, 95% CI 0.894–0.944; P<0.001). Distance-restricted analyses showed consistent patterns: at ≤30 km, cloud ≤7 RR=1.068 (95% CI 1.040–1.097; P<0.001) and cloud >7 RR=0.916 (95% CI 0.891–0.941; P<0.001). In the split-half temporal validation, the bidirectional threshold effect replicated across independent time periods (Table 4). The training set (2019–2022) and validation set (2023–2024) showed consistent direction and significance for both cloud strata, reducing the likelihood of overfitting.

The within-stratum variance-to-mean ratio of 4.7 indicated overdispersion in daily counts; however, the negative binomial model (which accommodates overdispersion) yielded a consistent null result (RR=0.982; P=0.826). The conditional Poisson estimator remains consistent under overdispersion when the conditional mean is correctly specified, as the conditional likelihood depends only on the mean structure and not on the variance function [13].

---

## Discussion

### Principal Findings

This study of 1,884,793 traffic accidents in Japan—the largest study to date incorporating cloud cover in a lunar-traffic analysis—yields three principal findings. First, the overall association between full moon and nighttime traffic accident frequency is null (RR=0.990; P=0.165), contradicting Onozuka et al.'s finding of a 4.2% increase [5] but consistent with the null literature on lunar-behavioral effects [1]. Second, this overall null masks a bidirectional threshold effect modified by cloud cover: accidents increase by 6.1% on full moon nights when skies are moderate-to-clear (cloud cover ≤7 tenths) and decrease by 8.0% when skies are heavily overcast (cloud cover >7 tenths). Third, the linear moon × cloud cover interaction is non-significant—the nonlinear threshold specification, rather than the linear interaction, reveals the pattern, as confirmed by formal nonlinearity testing (B-spline interaction LR test P<0.001) and split-half temporal validation (2019–2022 vs. 2023–2024).

### Resolution of the Onozuka-Tyndall Contradiction

The apparently contradictory findings of Onozuka et al. (2018) and Tyndall (2025) may be reconciled through the lens of cloud cover as an uncontrolled effect modifier. Onozuka et al. found a positive association (RR=1.042) using Japanese ambulance data without cloud cover adjustment [5]. Our overall null result, using the same country's data with cloud cover control, suggests that Onozuka et al.'s positive finding may reflect a residual cloud-cover-mediated confound: Japan's mean cloud cover of 7.0 tenths means that many "full moon" nights have no appreciable moonlight, and the direction of confounding depends on the correlation between cloud cover and other accident risk factors.

Tyndall (2025) found a protective effect of moonlight on pedestrian fatalities, particularly on clear nights [3]. Our cloud-stratified analysis is consistent with this: on clearer nights, moonlight increases—but so do accidents. The apparent discrepancy arises because Tyndall studied fatality severity (death given an accident) while we studied accident frequency (count of accidents). These are not contradictory outcomes. It is plausible that moonlight simultaneously increases accident frequency (through increased outdoor activity and exposure) while decreasing fatality rates (through improved visibility reducing the severity of each accident). This dual-pathway interpretation is consistent with the exposure-severity tradeoff observed in other road safety contexts.

### Mechanism

The positive association between full moon and accidents on moderate-to-clear nights (RR=1.061) is consistent with, but not demonstrated by, a behavioral exposure mechanism: visible moonlight may encourage outdoor activity, driving, and pedestrian movement at night, increasing the exposure denominator and thereby the accident count. This ecological association cannot distinguish between increased exposure and other pathways without individual-level activity data. The pattern is, however, broadly consistent with Redelmeier and Shafir's finding of increased motorcycle fatalities on full moon nights [6]—a population whose activity is weather-sensitive—and with Iio and Lord's finding that wildlife-vehicle collisions (driven by animal activity responding to illumination) increase dramatically on full moon nights [7].

The negative association on heavily overcast nights (RR=0.920) is more challenging to interpret. One possibility is that on full moon nights with unexpected heavy cloud cover, individuals who might have planned outdoor activities are deterred, resulting in reduced traffic volume compared to control nights with similar cloud cover but no full moon expectation. Alternatively, this may reflect a statistical artifact of the complementary stratification—if the positive effect on clear nights is genuine, the overall null constrains the overcast stratum to show a compensatory negative effect. Distinguishing these explanations requires traffic volume data that are not available in our dataset.

### Temporal Autocorrelation

The case-crossover design inherently addresses temporal autocorrelation by comparing within strata defined by year, month, and weekday, limiting comparisons to days separated by 7-day intervals. As a supplementary check, we fitted a standard Poisson generalized linear model to the daily count time series with Newey-West heteroscedasticity and autocorrelation consistent (HAC) standard errors (7 lags). The HAC standard error for the full moon coefficient was substantially larger than the model-based standard error (ratio 7.3), reflecting the strong day-of-week and seasonal autocorrelation in daily accident counts that the case-crossover design was specifically chosen to address. The HAC-adjusted confidence interval (RR=0.988, 95% CI 0.899–1.086) was wider but still included the null, consistent with the primary result. This confirms that the case-crossover approach provides the appropriate inference framework for this time series.

### Comparison with Prior Literature

Our overall null finding aligns with the broader skeptical literature on lunar effects [1], with Iio and Lord's finding that non-wildlife crashes show no full moon effect [7], and with recent null results for lunar effects on perinatal outcomes even when stratified by day and night [10]. However, our cloud-stratified finding adds nuance: the null is not the absence of a signal but the cancellation of opposing signals. This mirrors Cerri et al.'s conclusion that cloud cover × moon phase interaction is "critical" for understanding lunar effects on wildlife-vehicle collisions [4].

The magnitude of our cloud-stratified effect (6.1% increase on moderate-to-clear nights) is comparable to Onozuka et al.'s 4.2% overall effect [5] and Redelmeier and Shafir's 5% overall effect [6], suggesting that these prior studies may have detected the clear-sky component of the signal without recognizing the cloud-mediated cancellation.

### Strengths and Limitations

**Strengths.** This study has several strengths. First, the sample size (1,884,793 total accidents; 343,480 nighttime) provides substantial statistical power. The 95% confidence interval for the primary finding (0.976–1.004) rules out decreases larger than 2.4% and increases larger than 0.4%, establishing a well-powered null. Second, the case-crossover design inherently controls for day-of-week, month, and year effects—major confounders in traffic accident time series. Third, the integration of JMA cloud cover data with individual accident records enables the first cloud-stratified analysis of the lunar effect on traffic accidents. Fourth, the use of police-recorded accident data (rather than ambulance transport) provides more precise timing and categorization. Fifth, the cloud cover threshold finding was supported by formal nonlinearity testing (B-spline likelihood ratio test), AIC-based threshold optimization, and split-half temporal validation, reducing the likelihood that it reflects overfitting to a particular dataset partition.

**Limitations.** Several limitations should be noted. First, cloud cover was measured at the nearest JMA station rather than at the exact accident location. Sensitivity analyses restricting to accidents within 10 km of stations yielded consistent results, but local cloud variation cannot be excluded. Second, the cloud cover threshold (≤7 tenths) was identified through exploratory analysis rather than pre-specified. Although the dose-response pattern, bidirectional effect, split-half temporal validation, formal nonlinearity testing, and robustness across sensitivity analyses provide strong internal consistency, and the threshold aligns with the WMO broken-to-overcast cloud classification boundary [14], replication in an independent geographic dataset is warranted. Third, the NPA data do not include traffic volume, precluding direct testing of the behavioral exposure mechanism. Fourth, this study covers only 2019–2024, a period substantially affected by COVID-19 (2020–2021); however, sensitivity analyses excluding these years showed robust results. Fifth, the cloud cover data were derived from daily weather synopsis text rather than direct hourly measurements, introducing measurement imprecision. Sixth, urban-rural stratification was not performed due to the absence of an urbanization variable in the NPA data; given that artificial lighting attenuates moonlight effects [3], the true effect in rural areas may be larger than our estimate. Seventh, the effective moonlight variable, while physically motivated, has not been independently validated against ground-level lux measurements; its quantitative values should be interpreted as relative rather than absolute estimates of ground-level illumination. Eighth, multiple subgroup analyses (5 accident categories, 2 age groups, 4 cloud thresholds) were conducted without formal correction for multiple comparisons; however, the primary bidirectional finding (P<0.001 in both strata) would survive Bonferroni correction, and no individual accident-category subgroup attained significance. Ninth, extreme events (typhoons, natural disasters) were not specifically excluded; the case-crossover design comparing the same weekday within a month mitigates but does not eliminate this potential influence. Tenth, as an ecological study using aggregated daily counts, we cannot establish individual-level causal mechanisms; the associations reported here should be interpreted as ecological correlations consistent with, but not proof of, a moonlight-mediated pathway.

### Public Health Implications

The finding that nighttime traffic accidents increase by 6.1% on clear full moon nights, while modest in relative terms, has potential public health relevance given the large absolute number of nighttime accidents. If the behavioral exposure mechanism is correct, full moon nights may serve as a useful meteorological predictor for targeted road safety interventions—analogous to holiday weekends or severe weather warnings—particularly in rural areas where artificial lighting is sparse and moonlight has its greatest relative contribution to ambient illumination.

### Conclusions

The full moon's association with nighttime traffic accident frequency depends on atmospheric conditions: a 6.1% increase on moderate-to-clear nights and an 8.0% decrease on heavily overcast nights cancel to produce an overall null. This cloud cover threshold effect may help reconcile the contradictory findings of prior studies and demonstrates the critical importance of accounting for atmospheric conditions in any analysis of lunar effects on terrestrial events. The prevailing scientific consensus that "the full moon has no effect" and the popular belief that "full moons cause more accidents" may both be partially correct—the answer depends on whether you can see the moon.

---

## References

1. Rotton J, Kelly IW. Much ado about the full moon: A meta-analysis of lunar-lunacy research. Psychol Bull. 1985;97(2):286–306. doi:10.1037/0033-2909.97.2.286

2. Foster RG, Roenneberg T. Human responses to the geophysical daily, annual and lunar cycles. Curr Biol. 2008;18(17):R784–R794. doi:10.1016/j.cub.2008.07.003

3. Tyndall J. Road illumination and nighttime pedestrian deaths: Evidence from moonlight. Econ Transp. 2025;42(C):100411. doi:10.1016/j.ecotra.2025.100411

4. Cerri J, Stendardi L, Bužan E, Pokorny B. Accounting for cloud cover and circannual variation puts the effect of lunar phase on deer–vehicle collisions into perspective. J Appl Ecol. 2023;60:1698–1707. doi:10.1111/1365-2664.14432

5. Onozuka D, Nishimura K, Hagihara A. Full moon and traffic accident-related emergency ambulance transport: A nationwide case-crossover study. Sci Total Environ. 2018;644:801–805. doi:10.1016/j.scitotenv.2018.07.053

6. Redelmeier DA, Shafir E. The full moon and motorcycle related mortality: Population based double control study. BMJ. 2017;359:j5367. doi:10.1136/bmj.j5367

7. Iio K, Lord D. Does wildlife-vehicle collision frequency increase on full moon nights? A case-crossover analysis. Transp Res Part D Transp Environ. 2024;135:104386. doi:10.1016/j.trd.2024.104386

8. Armstrong BG, Gasparrini A, Tobias A. Conditional Poisson models: A flexible alternative to conditional logistic case cross-over analysis. BMC Med Res Methodol. 2014;14:122. doi:10.1186/1471-2288-14-122

9. Chambat F, Fougères AL, Elyildirim A. Slightly more births at full moon. C R Math. 2021;359(7):805–811. doi:10.5802/crmath.223

10. Windsperger K, Dorittke T, Muin DA, Kiss H, Oberaigner W, Leitner H, Farr A. The impact of lunar phases during day and night cycles on perinatal outcomes: A nationwide cohort study. Birth. 2026;53(1):192–200. doi:10.1111/birt.70013

11. National Police Agency of Japan. Traffic accident statistics open data (交通事故統計データ). Available from: https://www.npa.go.jp/publications/statistics/koutsuu/opendata/index_opendata.html

12. Japan Meteorological Agency. Past weather data download (過去の気象データ・ダウンロード). Available from: https://www.data.jma.go.jp/gmd/risk/obsdl/

13. Cameron AC, Trivedi PK. Regression Analysis of Count Data. 2nd ed. Cambridge University Press; 2013. doi:10.1017/CBO9781139013567

14. World Meteorological Organization. International Cloud Atlas: Manual on the Observation of Clouds and Other Meteors (WMO-No. 407). Geneva: WMO; 2017.

15. Krieg J. Influence of moon and clouds on night illumination in two different spectral ranges. Sci Rep. 2021;11:20642. doi:10.1038/s41598-021-98060-2


---

## Acknowledgments

**AI Disclosure:** Claude (Anthropic, claude-opus-4-6) assisted with data pipeline development, statistical analysis implementation, and manuscript drafting. All analytical decisions, result interpretation, and scientific conclusions were made by the human author. All references were verified against PubMed and CrossRef databases.

**Data and Code Availability:** All analysis code and data processing pipelines are available at https://github.com/rehabilitation-collaboration/fullmoon-accident. The NPA traffic accident data are publicly available from [11]. JMA meteorological data are publicly available from [12].

## Author Contributions (CRediT)

**Mizuki Shirai:** Conceptualization, Methodology, Software, Formal Analysis, Investigation, Data Curation, Writing – Original Draft, Writing – Review & Editing, Visualization, Project Administration.

## Conflict of Interest

The author declares no conflicts of interest per ICMJE guidelines.

## Funding

This research received no external funding.

## Data Availability

The traffic accident data used in this study are publicly available from the National Police Agency of Japan [11]. Japan Meteorological Agency surface observation data are publicly available [12]. All analysis code is available at: https://github.com/rehabilitation-collaboration/fullmoon-accident

---

## Figure Legends

**Figure 1.** Nighttime traffic accident counts by moon phase (8-bin classification), stratified by accident category. Each panel shows the mean daily accident count for each moon phase. Error bars represent 95% confidence intervals. The analysis is restricted to nighttime accidents (N=343,480).

**Figure 2.** Cloud cover threshold dose-response: Full moon rate ratios by cloud cover stratum. Rate ratios from conditional Poisson regression (M5 model) are shown for cloud cover thresholds at ≤5, ≤6, ≤7 tenths and >7 tenths. Error bars represent 95% confidence intervals. The dashed line indicates RR=1.0 (null effect). The bidirectional pattern—positive association under moderate-to-clear skies and negative association under heavy cloud cover—demonstrates the nonlinear threshold effect.

**Figure 3.** Forest plot of full moon rate ratios across subgroup and sensitivity analyses. Panels show: (a) overall and by accident category; (b) by age group; (c) by cloud cover threshold; (d) sensitivity analyses. The dashed line indicates RR=1.0 (null effect). All estimates are from the M5 binary model with conditional Poisson regression.

---

## Tables

### Table 1. Descriptive Statistics of the Study Population

| Characteristic | N | % |
|---|---|---|
| **Total accidents (all hours)** | 1,884,793 | 100.0 |
| **Nighttime accidents (analysis sample)†** | 343,480 | 18.2 |
| | | |
| **By year (nighttime)** | | |
|   2019 | 72,406 | 21.1 |
|   2020 | 55,932 | 16.3 |
|   2021 | 52,606 | 15.3 |
|   2022 | 54,577 | 15.9 |
|   2023 | 56,137 | 16.3 |
|   2024 | 51,822 | 15.1 |
| | | |
| **By accident category (nighttime)** | | |
|   Car-car collisions | 156,414 | 45.5 |
|   Pedestrian-involved | 62,398 | 18.2 |
|   Bicycle-involved | 53,491 | 15.6 |
|   Motorcycle-involved | 53,415 | 15.6 |
|   Single-vehicle | 17,762 | 5.2 |
| | | |
| **By severity (nighttime)** | | |
|   Non-fatal | 337,246 | 98.2 |
|   Fatal | 6,234 | 1.8 |
| | | |
| **By age group (nighttime)** | | |
|   <65 years | 295,476 | 86.0 |
|   ≥65 years | 48,004 | 14.0 |
| | | |
| **Moon phase exposure (dates)** | | |
|   Full moon nights | 162 | 7.4 |
|   Non-full-moon nights | 2,030 | 92.6 |
| | | |
| **Cloud cover (JMA, nighttime)‡** | | |
|   With data | 328,762 | 95.7 |
|   ≤7 tenths (moderate-to-clear) | 148,661 | 45.2 |
|   >7 tenths (heavily overcast) | 180,101 | 54.8 |
|   Mean (SD) | 7.0 (2.0) | |

† Restricted to nighttime (police classification "night" or "night without street lighting"), five accident categories (pedestrian, bicycle, motorcycle, car-car, single-vehicle), 2019–2024. Cloud cover–stratified analyses in Table 3 use date-level cloud cover (daily mean), yielding slightly different Ns (158,104 and 149,558) because all accidents on a qualifying date are included regardless of the individual accident's nearest-station cloud value.
‡ Cloud cover percentages use N=328,762 (accidents with JMA data) as denominator.

### Table 2. Primary Analysis: Full Moon Rate Ratios by Model Specification and Subgroup

| Analysis | Full Moon RR | 95% CI | P | N events |
|---|---|---|---|---|
| **Primary models (all nighttime)** | | | | |
|   M1: Unadjusted (phase) | 0.951 | 0.938–0.964 | <0.001 | 343,480 |
|   M2: Adjusted (phase + weather + holiday) | 0.954 | 0.941–0.967 | <0.001 | 343,480 |
|   M3: Interaction (phase × cloud) | 0.909 (main) | 0.844–0.979 | 0.011 | 343,480 |
|   M3: Full moon × cloud interaction | 1.007 | 0.996–1.018 | 0.191 | 343,480 |
|   M4: Effective moonlight (continuous) | 0.947 | 0.900–0.996 | 0.034 | 343,480 |
|   M5: Binary full moon | 0.990 | 0.976–1.004 | 0.165 | 343,480 |
| | | | | |
| **By accident category (M5)** | | | | |
|   Pedestrian | 1.009 | 0.976–1.043 | 0.608 | 62,398 |
|   Bicycle | 0.988 | 0.954–1.024 | 0.523 | 53,491 |
|   Motorcycle | 0.983 | 0.949–1.019 | 0.363 | 53,415 |
|   Car-car | 0.981 | 0.960–1.002 | 0.073 | 156,414 |
|   Single-vehicle | 1.035 | 0.973–1.100 | 0.278 | 17,762 |
| | | | | |
| **By age group (M5)** | | | | |
|   <65 years | 0.992 | 0.977–1.007 | 0.315 | 295,476 |
|   ≥65 years | 0.976 | 0.939–1.014 | 0.215 | 48,004 |

### Table 3. Cloud Cover Threshold Analysis: Full Moon Rate Ratios by Cloud Cover Stratum

| Cloud cover stratum | Full Moon RR | 95% CI | P | N events | N strata |
|---|---|---|---|---|---|
| ≤5 tenths | 1.011 | 0.920–1.111 | 0.820 | 10,777 | 25 |
| ≤6 tenths | 1.050 | 1.010–1.091 | 0.013 | 57,272 | 134 |
| ≤7 tenths | **1.061** | **1.036–1.086** | **<0.001** | 158,104 | 329 |
| >7 tenths | **0.920** | **0.899–0.942** | **<0.001** | 149,558 | 369 |

### Table 4. Sensitivity Analyses

| Analysis | Full Moon RR | 95% CI | P | N events |
|---|---|---|---|---|
| **Overall (M5)** | | | | |
| Primary | 0.990 | 0.976–1.004 | 0.165 | 343,480 |
| Distance ≤10 km | 0.991 | 0.967–1.015 | 0.441 | 117,436 |
| Distance ≤30 km | 0.992 | 0.976–1.009 | 0.359 | 260,960 |
| Distance ≤50 km | 0.992 | 0.977–1.006 | 0.270 | 311,355 |
| Excluding COVID (2020–2021) | 0.994 | 0.978–1.011 | 0.501 | 234,942 |
| NPA cloud cover | 0.996 | 0.982–1.010 | 0.552 | 343,480 |
| Negative binomial | 0.982 | 0.836–1.153 | 0.826 | 343,480 |
| Effective moonlight (M4) | 0.947 | 0.900–0.996 | 0.034 | 343,480 |
| | | | | |
| **Cloud ≤7 stratum** | | | | |
| Primary | 1.061 | 1.036–1.086 | <0.001 | 158,104 |
| Excluding COVID | 1.062 | 1.032–1.092 | <0.001 | 109,456 |
| Distance ≤10 km | 1.059 | 1.017–1.103 | 0.005 | 52,221 |
| Distance ≤30 km | 1.068 | 1.040–1.097 | <0.001 | 120,975 |
| Distance ≤50 km | 1.067 | 1.042–1.093 | <0.001 | 144,091 |
| | | | | |
| **Cloud >7 stratum** | | | | |
| Primary | 0.920 | 0.899–0.942 | <0.001 | 149,558 |
| Excluding COVID | 0.919 | 0.894–0.944 | <0.001 | 101,028 |
| Distance ≤10 km | 0.935 | 0.899–0.972 | <0.001 | 53,106 |
| Distance ≤30 km | 0.916 | 0.891–0.941 | <0.001 | 112,549 |
| Distance ≤50 km | 0.923 | 0.901–0.945 | <0.001 | 135,089 |
| | | | | |
| **Split-half validation** | | | | |
| Training (2019–2022) overall | 0.987 | 0.970–1.004 | 0.144 | 235,521 |
| Training cloud ≤7 | 1.064 | 1.034–1.095 | <0.001 | 107,273 |
| Training cloud >7 | 0.916 | 0.890–0.943 | <0.001 | 103,311 |
| Validation (2023–2024) overall | 0.996 | 0.972–1.021 | 0.762 | 107,959 |
| Validation cloud ≤7 | 1.049 | 1.008–1.092 | 0.018 | 50,831 |
| Validation cloud >7 | 0.929 | 0.895–0.965 | <0.001 | 46,247 |
