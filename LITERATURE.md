# LITERATURE.md — Full Moon × Traffic Accidents: Phase 0 Literature Review

**Project:** Full Moon × Traffic Accidents (Paper 5)
**Created:** 2026-03-24
**Purpose:** Benchmark paper summaries, citation map, and statistical methods reference for Introduction, Methods, and Discussion writing

---

## Summary Table

| # | Citation | Topic | Design | N | Country | Key Result |
|---|----------|--------|--------|---|---------|------------|
| 1 | Onozuka et al. 2018 | Full moon & emergency ambulance transport | Case-crossover | 842,554 transports | Japan | RR 1.042 (4.03% attributable) |
| 2 | Tyndall 2025 | Road illumination (moonlight) & pedestrian fatalities | Panel regression | 193,000 deaths | USA | −5% pedestrian deaths at full moon |
| 3 | Redelmeier & Shafir 2017 | Full moon & motorcycle fatalities | Double-control cross-sectional | 13,029 fatalities | US/UK/CA/AU | OR 1.26; +5% full moon, +32% supermoon |
| 4 | Chambat et al. 2021 | Full moon & births (methodological reference) | Gaussian least-squares | 38.7M births | France | Small but significant full-moon birth increase |
| 5 | Cerri et al. 2023 | Cloud cover × moon phase & deer-vehicle collisions | Negative binomial regression | 49,259 roadkill events | Slovenia | Cloud cover modifies lunar effect on roadkill |
| 6 | Rotton & Kelly 1985 | Meta-analysis of lunar-lunacy research | Meta-analysis | 37 studies | Various | Moon phase explains <1% of variance in "lunacy" |
| 7 | Iio & Lord 2024 | Full moon & wildlife-vehicle collisions | Case-crossover (double-control) | 10 years TX data | USA (Texas) | +45.8% WVC on full moon vs new moon nights |
| 8 | Windsperger et al. 2026 | Lunar phases & perinatal outcomes (day/night stratified) | Nationwide cohort | Austrian birth registry | Austria | No significant effect on stillbirth/labor outcomes |

> **Note on "Knott 2024":** No paper by an author named "Knott" was found on full moon and traffic or wildlife collisions. The 2024 paper from Texas A&M on wildlife-vehicle collisions (matching all other search criteria) is authored by Iio & Lord. This has been entered as Paper #7.

---

## Paper 1: Onozuka et al. (2018)

### Bibliographic Information
- **Authors:** Daisuke Onozuka, Kunihiro Nishimura, Akihito Hagihara
- **Title:** Full moon and traffic accident-related emergency ambulance transport: A nationwide case-crossover study
- **Journal:** Science of the Total Environment
- **Year:** 2018
- **Volume/Pages:** 644: 801–805
- **DOI:** 10.1016/j.scitotenv.2018.07.053
- **PMID:** 29990928
- **Epub:** 2018 Jul 11

### Study Design
Time-stratified case-crossover study using conditional Poisson regression. Full moon nights were compared to non-full-moon control nights, controlling for day-of-week, season, and year by time-stratified matching.

### Data
- **Source:** National Fire and Disaster Management Agency of Japan (daily emergency ambulance transport data)
- **N:** 842,554 emergency transports due to road traffic crashes
- **Period:** 2010–2014 (62 full moon nights, 1,764 control nights)
- **Country:** Japan (all 47 prefectures)

### Methods
Conditional Poisson regression within time-stratified case-crossover design. Attributable fraction calculated from pooled adjusted relative risks.

### Key Results
- Pooled adjusted RR for full moon nights: **1.042** (95% CI: 1.021–1.064)
- **4.03%** (95% CI: 2.06–5.93%) of cases attributable to full moon nights (~1,192 cases over study period)
- Subgroup effects: males, individuals aged ≥40 years, and incidents occurring before midnight showed stronger associations
- No significant interaction with weather conditions reported

### Limitations
- Emergency transport data (not actual crash records); severity unverified
- Cannot distinguish between increased driving activity on full moon nights vs. actual behavioral change
- Cloud cover not accounted for
- Ecological study design at the day level; cannot control for all unmeasured confounders

### Relevance to Our Study
This is the **primary comparator for our study**. Onozuka et al. found a positive association (RR ~1.04) between full moon and traffic accident emergency transport in Japan using national data. Our study extends this by: (1) examining crash-type heterogeneity (pedestrian vs. vehicle-vehicle), (2) incorporating cloud cover as a confounder/modifier, and (3) using police accident records (not ambulance calls) for 2019–2024.

---

## Paper 2: Tyndall (2025)

### Bibliographic Information
- **Author:** Justin Tyndall (University of Hawaiʻi Economic Research Organization & Department of Economics)
- **Title:** Road illumination and nighttime pedestrian deaths: Evidence from moonlight
- **Journal:** Economics of Transportation
- **Year:** 2025
- **Volume:** 42(C)
- **Article number / PII:** S221201222500019X
- **DOI:** 10.1016/j.ecotra.2025.100411

### Study Design
Panel regression (fixed-effects OLS and negative binomial), exploiting quasi-random variation in moonlight intensity across nights. Moonlight estimated via algorithm originally developed for ecological research. Satellite data on artificial light levels used to examine heterogeneity by ambient lighting context.

### Data
- **Source:** US Fatality Analysis Reporting System (FARS), NHTSA; satellite nighttime lights; moonlight illumination algorithm
- **N:** 193,000 nighttime pedestrian deaths
- **Period:** 1975–2022
- **Country:** USA

### Methods
OLS and negative binomial panel regressions with night fixed effects. Moonlight illuminance (lux) as the key continuous predictor. Interaction with satellite-measured artificial light to test heterogeneity.

### Key Results
- **−5%** fewer nighttime pedestrian deaths on the brightest full moon nights vs. new moon nights
- Effect strongest in rural areas with low artificial light: up to **−40%** in the lowest artificial-light areas
- Effect attenuates in high-artificial-light urban areas (illumination substitution)
- Mechanism: moonlight improves driver visibility of pedestrians; effect not due to behavioral change in pedestrians

### Limitations
- US context with extensive artificial lighting; effect size may not generalize globally
- Does not distinguish accident types beyond pedestrian fatalities
- Cannot rule out behavioral selection (fewer pedestrians on dark nights)
- Cloud cover included as a control variable but interaction with moon phase not the primary focus

### Relevance to Our Study
**Key antagonist finding**: Tyndall finds that full moon *reduces* pedestrian fatalities (−5%) via improved illumination. This is the opposite direction from Onozuka's positive association. This apparent contradiction is central to our study's motivation: we hypothesize that moon illumination benefits pedestrian safety but may worsen vehicle-vehicle collisions via other mechanisms (glare, increased traffic volume on bright nights). Tyndall's methodology for handling moonlight illuminance and artificial light controls is directly informative for our Methods section.

---

## Paper 3: Redelmeier & Shafir (2017)

### Bibliographic Information
- **Authors:** Donald A. Redelmeier, Eldar Shafir
- **Title:** The full moon and motorcycle related mortality: population based double control study
- **Journal:** BMJ
- **Year:** 2017
- **Volume/Issue:** 359: j5367
- **DOI:** 10.1136/bmj.j5367
- **PMID:** 29229755
- **PMCID:** PMC5721903
- **Published:** December 11, 2017

### Study Design
Population-based, individual-level, double-control cross-sectional analysis. Controls defined as the same weekday one week before and one week after each full moon night, controlling for weekday, seasonal, and annual trends.

### Data
- **Source:** US National Highway Traffic Safety Administration (NHTSA) registry of motor vehicle crashes
- **N:** 13,029 motorcycle fatalities; 494 full moon nights; 65 supermoon nights
- **Period:** 1975–2014 (40 years)
- **Country:** USA (primary); replication in UK, Canada, Australia

### Methods
Double-control design (two control nights per case night). Conditional odds ratios from matched case-control analysis. Relative risk calculated from observed/expected ratio. Supermoon subset analysis (perigee ≤360,000 km).

### Key Results
- Full moon nights: **9.10 deaths/night** vs. 8.64 on control nights
- Relative risk: **1.05** (95% CI: 1.02–1.09; P=0.005)
- Conditional OR: **1.26** (95% CI: 1.17–1.37; P<0.001)
- Absolute excess: ~226 additional deaths over 40-year study period
- Supermoon nights: **10.82 deaths/night** (+32% vs regular full moon nights: 8.84/night)
- Effect replicated in UK, Canada, Australia
- No significant interaction with weather, season, or road type

### Limitations
- Residual confounding by traffic volume (more motorcyclists ride on clear full moon nights)
- Cloud cover not explicitly accounted for in primary analysis
- Cannot determine whether increased deaths reflect increased exposure or increased crash rate per exposure
- Mechanism ambiguous: distraction (glare, aesthetics) vs. exposure (more riders on bright nights)

### Relevance to Our Study
Provides the most rigorous existing methodology for full moon × fatal crash analysis. The **double-control design** (one week before/after) is directly adoptable for our case-crossover. Key finding: positive association for motorcycle fatalities — consistent with Onozuka but seemingly contradicting Tyndall (pedestrian). The Redelmeier result supports our hypothesis that full moon may increase vehicle-vehicle/motorcycle crash risk. The supermoon extension suggests a dose-response relationship with illumination that we should examine.

---

## Paper 4: Chambat et al. (2021)

### Bibliographic Information
- **Authors:** Frédéric Chambat, Anne-Laure Fougères, Alexandre Elyildirim
- **Title:** Slightly more births at full moon
- **Journal:** Comptes Rendus. Mathématique
- **Year:** 2021
- **Volume/Issue:** 359(7): 805–811
- **DOI:** 10.5802/crmath.223
- **Received:** January 25, 2021; Accepted: May 8, 2021
- **Open Access:** Yes (DOAJ indexed)

### Study Design
Statistical analysis of time-series data with quasi-periodic and discrete signal decomposition. Nonlinear Gaussian least-squares method applied to remove seasonal, weekly, and holiday effects; likelihood ratio test on residuals.

### Data
- **Source:** French national birth registry
- **N:** 38.7 million births
- **Period:** 50-year dataset
- **Country:** France

### Methods
Non-linear Gaussian least-squares to decompose the birth time series into quasi-periodic and discrete components. Residuals tested for lunar effect using likelihood ratio test (p = 5 × 10⁻⁵). Lunar month modeled as 30 discrete days.

### Key Results
- Very small but **highly statistically significant** increase in births at full moon (p = 5 × 10⁻⁵)
- Effect size is tiny; likely a self-fulfilling prophecy (elective delivery scheduling around full moon)
- Statistical significance achieved due to massive N (38.7M births)

### Limitations
- Cannot distinguish natural labor from scheduled/induced deliveries
- Tiny effect size raises questions about clinical/public health significance
- French-specific context

### Relevance to Our Study
**Methodological reference, not a direct comparator.** Chambat et al. demonstrate the importance of: (1) properly accounting for periodic confounders (weekly, seasonal, holiday cycles) before testing lunar effects, and (2) distinguishing statistical significance from practical significance with large N. Their decomposition approach is relevant to our confounder-adjustment strategy. Their null-hypothesis framework (likelihood ratio test on lunar-cycle residuals) may inform our sensitivity analyses.

---

## Paper 5: Cerri et al. (2023)

### Bibliographic Information
- **Authors:** Jacopo Cerri, Laura Stendardi, Elena Bužan, Boštjan Pokorny
- **Title:** Accounting for cloud cover and circannual variation puts the effect of lunar phase on deer–vehicle collisions into perspective
- **Journal:** Journal of Applied Ecology
- **Year:** 2023
- **Volume/Pages:** 60: 1698–1707
- **DOI:** 10.1111/1365-2664.14432
- **First published online:** May 19, 2023

### Study Design
Observational longitudinal analysis using negative binomial regression. Nationwide roadkill monitoring data; cloud cover modeled as a continuous modifier of moon illumination effect.

### Data
- **Source:** Slovenian national roadkill monitoring database (collected by hunters, legally required)
- **N:** 49,259 roe deer roadkill events
- **Period:** 2010–2019
- **Country:** Slovenia (Central Europe)
- **Species:** Roe deer (Capreolus capreolus)

### Methods
Negative binomial regression with cloud cover × illuminated moon fraction interaction term. Circannual variation controlled via seasonal harmonics. Road traffic volume estimated from country-level proxies.

### Key Results
- Roadkill peaks under **medium to high cloud cover**, decreases at very low or very high cloudiness
- This pattern is more pronounced on **full moon nights** — i.e., cloud cover modifies the lunar effect
- Proposed mechanism: full moon + partial cloud cover → diffuse illumination that facilitates deer foraging → more road crossings; but very high cloud cover suppresses this
- Alternatively, cloud cover may affect human driving activity (fewer outdoor activities under heavy cloud)
- Full moon effect without cloud-cover adjustment is attenuated and inconsistent

### Limitations
- Roadkill ≠ crash (carcasses may not be reported immediately; precise time of collision unknown)
- Cannot separate animal behavior effects from driver behavior effects
- Traffic volume not measured at high resolution
- Slovenia-specific wildlife ecology may not generalize

### Relevance to Our Study
**Directly methodologically relevant and critically important.** Cerri et al. demonstrate that failing to account for cloud cover in moon-phase analyses produces misleading results. This is the core methodological justification for our inclusion of cloud cover data (JMA cloud cover observations). Their cloud cover × moon illumination interaction term is a model for our own interaction analysis. The finding that cloud cover modifies (and sometimes reverses) lunar effects is a key piece of evidence motivating our study design.

---

## Paper 6: Rotton & Kelly (1985)

### Bibliographic Information
- **Authors:** James Rotton, Ivan W. Kelly
- **Title:** Much ado about the full moon: A meta-analysis of lunar-lunacy research
- **Journal:** Psychological Bulletin
- **Year:** 1985
- **Volume/Issue:** 97(2): 286–306
- **DOI:** 10.1037/0033-2909.97.2.286
- **PMID:** 3885282
- **Published:** March 1985

### Study Design
Systematic review and meta-analysis of 37 published and unpublished studies on the relationship between lunar phase and human behavior/psychiatric outcomes.

### Data
- **Source:** 37 studies examining mental hospital admissions, psychiatric disturbances, crisis calls, homicides, and criminal offenses
- **N:** 37 studies
- **Period:** Circa 1970s–early 1980s
- **Countries:** Various (primarily USA)

### Methods
Meta-analysis combining effect size estimates across studies. Moderator analyses by sex, publication status, geographic features (latitude, population density), and type of outcome. Weekly cycles explicitly examined as competing explanations.

### Key Results
- Moon phase accounts for **<1% of variance** in behaviors classified as "lunacy"
- Statistically significant findings in the literature attributable to: inappropriate statistical analyses, failure to account for weekly cycles, publication bias
- No meaningful lunar effect on mental hospital admissions, suicide, crisis calls, homicide, or other criminal offenses

### Limitations
- Restricted to behavioral/psychiatric outcomes; traffic outcomes not included
- Some included studies had methodological weaknesses
- Publication era: 1985 methods predate modern meta-analytic standards (no PRISMA, no formal heterogeneity testing)

### Relevance to Our Study
**Classic null-result reference for the Introduction.** Rotton & Kelly is the canonical citation for "the full moon effect does not exist" and is cited extensively in any lunar effects paper. We cite it to acknowledge the skeptical prior, and to position our traffic-accident study as examining a specific, mechanistically plausible domain (illumination-mediated visibility) rather than the "lunacy" hypothesis tested by Rotton & Kelly. The <1% variance figure frames the prior and justifies our focus on mechanism-specific analysis.

---

## Paper 7: Iio & Lord (2024)

### Bibliographic Information
- **Authors:** Kentaro Iio, Dominique Lord
- **Title:** Does wildlife-vehicle collision frequency increase on full moon nights? A case-crossover analysis
- **Journal:** Transportation Research Part D: Transport and Environment
- **Year:** 2024
- **Volume/Article:** 135: 104386
- **DOI:** 10.1016/j.trd.2024.104386
- **Institution:** Zachry Department of Civil and Environmental Engineering, Texas A&M University

> **Note:** The original task listed this as "Knott 2024." No paper by a "Knott" author was found on this topic. Iio & Lord 2024 matches all other descriptors (USA, Texas, wildlife-vehicle collisions, full moon, 2024).

### Study Design
Case-crossover analysis with double-control design. Full moon nights compared to new moon nights (and to nights one week before/after as double controls) for wildlife-vehicle collisions (WVCs) vs. non-WVCs in Texas.

### Data
- **Source:** Texas Department of Transportation crash database
- **N:** 10 years of collision data
- **Period:** January 2011–January 2020
- **Country:** USA (Texas)

### Methods
Matched case-crossover with double controls (same weekday 1 and 2 weeks before/after). Separate analysis for WVCs and non-WVCs. Regional sub-analysis (8 Texas regions). Rural vs. urban stratification.

### Key Results
- **+45.8%** increase in WVCs on full moon nights vs. new moon nights (95% CI: 29.94%–61.29%)
- **No significant difference** in non-WVCs (non-wildlife crashes) on full moon nights (95% CI: −2.58%–1.45%)
- Effect larger in rural areas (Low Plains: +57.8% to +125% in some regions)
- Effect lower in urban areas (capital area: lower relative risk, not statistically significant)
- Proposed mechanisms: increased wildlife activity on bright nights + increased driver exposure

### Limitations
- Wildlife species not identified in crash records
- Illumination intensity not measured at high spatial resolution over the study period
- Traffic volume variation between full and new moon nights not fully accounted for
- Behavioral change in drivers not measurable

### Relevance to Our Study
**Strong methodological parallel and supporting evidence.** Iio & Lord demonstrate that full moon increases animal-vehicle (non-human) collisions via the illumination-exposure mechanism, while non-WVCs are unaffected. This supports a mechanism-specific (illumination-mediated behavior change in vulnerable road users) rather than global crash-rate hypothesis. Their case-crossover double-control design is closely aligned with our approach. The rural-urban heterogeneity finding is directly analogous to our hypothesis that the full moon effect on pedestrian crashes (illumination benefit) may differ from vehicle-vehicle crashes.

---

## Paper 8: Windsperger et al. (2026)

### Bibliographic Information
- **Authors:** Karin Windsperger, Tim Dorittke, Dana A. Muin, Herbert Kiss, Wilhelm Oberaigner, Hermann Leitner, Alex Farr
- **Title:** The Impact of Lunar Phases During Day and Night Cycles on Perinatal Outcomes: A Nationwide Cohort Study
- **Journal:** Birth
- **Year:** 2026 (March)
- **Volume/Pages:** 53(1): 192–200
- **DOI:** 10.1111/birt.70013
- **PMID:** 40847652
- **Epub:** August 23, 2025
- **Institution:** Medical University of Vienna; UMIT University for Health Sciences, Hall in Tirol; Tyrolean Federal Institute for Integrated Care, Innsbruck, Austria

> **Note:** This paper is about perinatal outcomes, not traffic accidents. It is included here as a methodological reference for day/night stratification of lunar phase effects and as an example of recent (2026) lunar-cycle research design.

### Study Design
Retrospective nationwide cohort study using prospective population-based birth registry data. Day (06:00–20:59) vs. night (21:00–05:59) delivery stratification applied across all lunar phases.

### Data
- **Source:** Austrian national birth registry (all 82 obstetric departments)
- **N:** Nationwide Austrian birth data (exact N not specified in abstract)
- **Period:** Registry-based (multi-year)
- **Country:** Austria
- **Inclusion criteria:** Singleton pregnancy, ≥23 weeks gestation, ≥500g birthweight, spontaneous labor (excluded elective C-section and induction)

### Methods
Cohort study comparing birth outcomes (stillbirth rate, labor duration, neonatal short-term outcomes) across lunar phases, stratified by day vs. night delivery to account for illumination effects.

### Key Results
- Hypothesis that full moon/new moon significantly affects stillbirth rate, labor duration, or neonatal outcomes **was not confirmed**
- Large dataset may suggest a **trend toward longer maximum labor duration** during nighttime births associated with moon phases vs. daytime births (not statistically significant)
- First study to explicitly consider day/night illumination as a modifier of the lunar effect on human biological outcomes

### Limitations
- Perinatal outcomes are biologically distinct from traffic outcomes; direct comparability limited
- Results not significant; may be underpowered for small effects or the effect genuinely absent
- Austrian single-country context

### Relevance to Our Study
**Methodological reference for day/night stratification.** Windsperger et al. demonstrate the importance of separately analyzing day and night periods when examining lunar phase effects, since moonlight only operates at night. This directly informs our decision to restrict our main analysis to nighttime crashes and to perform day/night sensitivity analyses. Their null result is also relevant background: the full moon effect on biological outcomes is modest at most, reinforcing the mechanistic (illumination/visibility) rather than tidal or gravitational hypothesis in our framework.

---

## Citation Map for Introduction

### Paragraph 1: Opening — The full moon as a cultural belief and scientific question
- Rotton & Kelly 1985 — "Despite widespread popular belief in lunar effects, a meta-analysis of 37 studies found that moon phase accounts for <1% of variance in behaviors classified as 'lunacy' [CITE]"

### Paragraph 2: Traffic safety as a distinct domain — illumination mechanism
- Tyndall 2025 — "Road illumination reduces nighttime pedestrian fatalities; moonlight provides a natural experiment on lighting effects [CITE]"
- Cerri et al. 2023 — "Cloud cover substantially modifies the effective illumination from the moon and thereby alters wildlife-vehicle collision rates [CITE]"

### Paragraph 3: Existing evidence for full moon × traffic accidents
- Onozuka et al. 2018 — "In Japan, full moon nights were associated with a 4.03% increase in emergency ambulance transport for traffic accidents [CITE]"
- Redelmeier & Shafir 2017 — "Motorcycle fatalities in the US increased by 5% on full moon nights and by 32% on supermoon nights, with replication across four countries [CITE]"
- Iio & Lord 2024 — "Wildlife-vehicle collisions in Texas increased by 46% on full moon compared to new moon nights, while non-wildlife crashes were unaffected [CITE]"

### Paragraph 4: The Onozuka-Tyndall contradiction and our hypothesis
- Onozuka et al. 2018 — positive association (full moon → more accidents)
- Tyndall 2025 — negative association (full moon → fewer pedestrian deaths)
- Redelmeier & Shafir 2017, Iio & Lord 2024 — supporting mechanism-specific heterogeneity
- **Our hypothesis:** effect direction depends on accident type (pedestrian ↓ via visibility improvement; vehicle-vehicle ↑ via behavioral/exposure mechanisms)

### Paragraph 5: Methodological gaps — cloud cover and crash-type stratification
- Cerri et al. 2023 — prior studies without cloud cover adjustment produce inconsistent results
- Chambat et al. 2021 — importance of proper periodic confounder removal
- Onozuka et al. 2018 — did not account for cloud cover
- Redelmeier & Shafir 2017 — did not explicitly account for cloud cover

### Paragraph 6: Study objectives
- All 8 papers (framing): "Addressing these gaps, we examine..."

---

## Statistical Methods Summary

The following methods from the benchmark papers are directly relevant to our analysis design:

### 1. Case-Crossover Design (Primary Approach)
- **Source:** Onozuka et al. 2018; Redelmeier & Shafir 2017; Iio & Lord 2024
- **Implementation:** Time-stratified case-crossover. Each full moon night is its own case; control nights are the same weekday 1 and 2 weeks before and after (double-control design per Redelmeier). Conditional Poisson regression for count outcomes.
- **Advantage:** Eliminates between-person and between-period confounders by design; controls for day-of-week, seasonal, and annual trends automatically.

### 2. Moon Illumination Quantification
- **Source:** Tyndall 2025; Cerri et al. 2023
- **Implementation:** Tyndall uses a continuous moonlight illuminance algorithm (lux, originally from ecological research). Cerri uses "illuminated fraction of the moon" (0–1 scale). We will use PyEphem to calculate moon illumination fraction and angular altitude for each crash night/prefecture in Japan.
- **Key decision:** Binary full moon (±1 day) and continuous illumination fraction as separate predictors.

### 3. Cloud Cover as Confounder/Modifier
- **Source:** Cerri et al. 2023 (primary); Tyndall 2025 (control variable)
- **Implementation:** Cerri models cloud cover × moon illumination interaction. Tyndall uses satellite nighttime lights to proxy for ambient light. We will use JMA meteorological station cloud cover (oktas) matched by prefecture. Include cloud cover as a main effect and as an interaction term with moon illumination.
- **Critical:** Failure to adjust for cloud cover biases the moon phase coefficient toward null (cloud blocks moonlight on many full moon nights).

### 4. Crash-Type Stratification
- **Source:** Iio & Lord 2024 (WVC vs. non-WVC); Tyndall 2025 (pedestrian-specific)
- **Implementation:** Stratify primary analysis by crash type: (a) pedestrian-involved, (b) vehicle-vehicle, (c) single-vehicle, (d) motorcycle-involved. Test whether direction/magnitude of full moon effect differs across types (heterogeneity test).

### 5. Seasonal and Trend Adjustment
- **Source:** Cerri et al. 2023 (circannual harmonics); Chambat et al. 2021 (periodic decomposition)
- **Implementation:** In non-case-crossover supplementary analyses, include month-of-year fixed effects or Fourier seasonal terms. Case-crossover design handles this via matching, but verify with sensitivity analyses.

### 6. Double-Control Design
- **Source:** Redelmeier & Shafir 2017; Iio & Lord 2024
- **Implementation:** Use same-weekday nights at ±1 week and ±2 weeks as controls (4 controls per case). Conditional logistic or conditional Poisson regression. Provides tighter control than single-control (±1 week only).

### 7. Attributable Fraction
- **Source:** Onozuka et al. 2018
- **Formula:** AF = (RR − 1)/RR × 100; applied to full moon nights. Provides public health-interpretable magnitude.

### 8. Rural-Urban Stratification
- **Source:** Iio & Lord 2024; Tyndall 2025
- **Implementation:** Stratify by prefecture-level urbanization (DID/non-DID classification per Japanese definition). Tyndall shows largest effects in low-artificial-light areas; we expect similar heterogeneity.

---

## Key Gaps Identified in Literature

1. **Cloud cover not adjusted**: Onozuka 2018 and Redelmeier 2017 do not account for cloud cover. Cerri 2023 shows this matters critically.
2. **Crash type aggregation**: Most papers combine all crash types. Tyndall (pedestrian-specific) and Iio & Lord (WVC-specific) suggest strong crash-type heterogeneity. No paper simultaneously analyzes pedestrian vs. vehicle-vehicle in the same dataset.
3. **Japan-specific gap**: Onozuka 2018 used ambulance call data (proxy); no study uses Japanese police crash records with crash-type stratification.
4. **Day/night stratification**: Windsperger 2026 highlights the importance of this; most traffic studies restrict to nighttime but do not formally test day/night interaction.
5. **Supermoon analysis**: Only Redelmeier 2017 examines supermoons as a dose-response test. This is replicable in our dataset with PyEphem perigee calculations.

---

*Last updated: 2026-03-24*
