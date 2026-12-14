# Full moon and night-time injury road traffic accidents in Japan, 2019-2024: a time-stratified case-crossover study of police-reported data

Mizuki Shirai, MHS

Specified Nonprofit Corporation Rehabilitation Collaboration, Suita, Osaka, Japan

Corresponding author: Mizuki Shirai, rehabilitation.collaboration@gmail.com. ORCID: 0009-0005-3615-0670

## Notice of Retraction and Replacement

Date of this notice: 15 December 2026.

This article replaces the version posted on SSRN on 27 July 2026 (abstract 7157582), which is retracted. An audit in December 2026 found errors that changed its main conclusion. The cloud cover analyses used one national value per night instead of the cloud cover near each accident. Standard errors ignored overdispersion. The cut-off of 7 tenths had been chosen after seeing the results. The data counted dawn accidents as dark-night accidents, missed accidents reported late for December 2024, and misread some weather summaries. With these corrected, the reported 6.1% increase on clear full-moon nights is not seen. The analysis was planned again and redone, and the text was rewritten. The first version is kept in the repository under the tag v1.0-as-posted, and every corrected item is listed in CORRECTIONS.md there.

End of Notice.

## Abstract

Background: Studies of the full moon and road traffic injuries disagree. The first version of this study reported more accidents on clear full-moon nights and fewer under cloud, but it contained errors and is replaced here.

Methods: We used National Police Agency open data on injury road traffic accidents in Japan and counted accidents at night proper on {{describe.nights|n}} nights from 2019 to 2024. Full-moon nights had at least 98% of the lunar disc lit at 21:00. Conditional Poisson models with strata of year, month and weekday compared full-moon nights with other nights, with standard errors scaled for overdispersion. A second model linked each accident to the night weather summary of the nearest of {{describe.stations|n}} weather stations and compared counts per station and night under cloud cover of 7 tenths or less and above 7 tenths.

Results: There were {{describe.events|n}} accidents, {{main.full_moon_events|n}} of them on {{describe.full_moon_nights|n}} full-moon nights. The rate ratio for full-moon nights was {{main.full_moon.rr|r3}} (95% CI {{main.full_moon.lo|r3}} to {{main.full_moon.hi|r3}}). It was {{cloud.clear_le7.rr|r3}} ({{cloud.clear_le7.lo|r3}} to {{cloud.clear_le7.hi|r3}}) under cloud cover of 7 tenths or less and {{cloud.cloudy_gt7.rr|r3}} ({{cloud.cloudy_gt7.lo|r3}} to {{cloud.cloudy_gt7.hi|r3}}) above 7 tenths. The difference between the two had P {{cloud.ratio_cloudy_to_clear.p|peq}}, and P {{sensitivity.cloud_without_covid_years.ratio_cloudy_to_clear.p|peq}} without 2020 and 2021.

Conclusions: Night-time injury accidents in Japan were neither more nor less frequent on full-moon nights. The small difference by cloud cover rests on a cut-off chosen after seeing earlier results and was not stable.

Keywords: full moon; road traffic accidents; cloud cover; case-crossover; Japan.

## Introduction

The idea that the full moon changes human behaviour is old, and a meta-analysis found little support for it [1]. For road traffic, moonlight raises light levels outdoors at night, which could make road users easier to see [4]. Studies of road traffic injuries point in different directions. Redelmeier and Shafir reported more motorcycle deaths on full-moon nights than on control nights one week earlier and later [2]. A nationwide time-stratified case-crossover study in Japan reported slightly more ambulance transports for traffic accidents on full-moon days [3]. In the United States, Tyndall counted pedestrian deaths per night and found about 5% fewer on the brightest moonlit nights than on nights without moonlight [4]. In that study, the reduction appeared on cloud-free nights only [4].

The first version of this study used police records from Japan [5]. It reported no overall association, a 6.1% increase on full-moon nights with cloud cover of 7 tenths or less, and an 8.0% decrease above 7 tenths. It suggested that cloud cover could explain why earlier studies disagree. An audit later found errors in how cloud cover was measured, how uncertainty was estimated and how the data were read. The cut-off of 7 tenths had also been chosen after looking at the data. These errors are summarised in the notice above.

Here we planned the analysis again before computing any result. We asked whether night-time injury accidents in Japan are more or less frequent on full-moon nights. We also asked whether any association differs by cloud cover at the weather station nearest to each accident.

## Methods

### Design and data

We used a time-stratified case-crossover design, analysed with conditional Poisson regression on counts [6,7]. Accident data were the main records of the National Police Agency open data for 2019 to 2025 [8]. The data hold one record per road traffic accident in which a person was killed or injured. Accidents with property damage only are not included. Each record has the date and time, the police day-night code, a holiday code, and the latitude and longitude. The records carry no names or other direct identifiers and are free to download. We read all seven yearly files because accidents reported late appear in the next year's file, and then selected accidents by their date. No accident appeared in two files. The report follows the STROBE and RECORD statements [12,13].

### Nights, full moon and holidays

A night ran from 09:00 to 09:00 Japan Standard Time, which gave {{describe.nights|n}} nights from 1 January 2019 to 31 December 2024. We counted accidents coded by the police as night proper. The hour after sunset and the hour before sunrise have their own codes and were not counted. We know of no study that has checked how accurately this code is recorded. A night was a full-moon night when at least 98% of the lunar disc, seen from the centre of the Earth, was lit at 21:00 on its first date, as in the first version. The police holiday code was used to mark public holidays and days before a public holiday. On {{flow.study_dates_with_mixed_holiday_codes|n}} dates the records of a single date carried different codes, and we used the code that most of them carried.

### Cloud cover

Cloud cover came from the night weather summaries (18:00 to 06:00) of the Japan Meteorological Agency daily data [9]. Of the 50 stations used in the first version, Chiba and Yamaguchi had no night summaries and were left out. Each accident with valid coordinates was linked to the nearest of the remaining {{describe.stations|n}} stations by great-circle distance and to that station's summary for the same night. No person-level data were linked. The summary text was turned into tenths with the values and weights of the first version. Unlike the first version, the text was split at "then" before "briefly" and "at times", following the agency's definitions of these terms [10]. Notes on accompanying phenomena such as thunder were removed before reading. Texts containing an unknown word were left missing. We split cloud cover at 7 tenths only to test the claim of the first version.

### Statistical analysis

The main model counted accidents per night and compared full-moon nights with other nights in strata of year, month and weekday. It included indicators for public holidays and for days before a public holiday. Standard errors were multiplied by the square root of the Pearson dispersion, as described by Armstrong and colleagues [6]. The cloud model counted accidents per station and night, in strata of station, year, month and weekday. It included indicators for full moon, cloud cover above 7 tenths, their product and the two holiday terms. From it we took the rate ratio under each level of cloud cover and their ratio, which tests the difference. Strata with no accident or a single row carry no information and were dropped. We wrote the conditional likelihood out because a common implementation drops strata in which all counts are equal. Its estimates were checked against a Poisson model with one indicator per stratum. Analyses used Python {{software.python|s}}, SciPy {{software.scipy|s}}, statsmodels {{software.statsmodels|s}} and PyEphem {{software.ephem|s}}.

### Sensitivity analyses

Three sensitivity analyses were fixed before any result was computed. The first left out 2020 and 2021, the years most affected by the COVID-19 pandemic, in both models. The second fitted the main model as a negative binomial model with one indicator per stratum and its dispersion estimated from the data [11]. The third restricted the cloud model to accidents within {{settings.near_km|f0}} km of their station.

## Results

The seven files held {{flow.records_in_files|n}} records, and {{flow.records_in_study_nights|n}} of them fell on the study nights. Of these, {{flow.of_which_from_later_files|n}} came from the file of the following year. In all, {{flow.night_proper_code_22|n}} accidents were coded as night proper (Table 1). Of them, {{flow.night_with_place|n}} had coordinates within Japan, and {{flow.night_with_place_and_station_cloud|n}} were linked to a station and night with a cloud value. The median distance from an accident to its station was {{describe.distance_km_median|f1}} km, and {{describe.share_within_near_km|pct1}}% of accidents were within {{settings.near_km|f0}} km.

There were {{describe.full_moon_nights|n}} full-moon nights. The rate ratio for full-moon nights was {{main.full_moon.rr|r3}} (95% CI {{main.full_moon.lo|r3}} to {{main.full_moon.hi|r3}}; P {{main.full_moon.p|peq}}; Table 2). The counts varied {{main.phi|f1}} times more than a Poisson model assumes, and the standard errors were scaled accordingly.

The cloud model used {{cloud.rows|n}} station-nights in {{cloud.strata|n}} informative strata, and {{cloud.dropped.rows|n}} station-nights without information were dropped. Under cloud cover of 7 tenths or less, the rate ratio for full-moon nights was {{cloud.clear_le7.rr|r3}} ({{cloud.clear_le7.lo|r3}} to {{cloud.clear_le7.hi|r3}}; P {{cloud.clear_le7.p|peq}}). Above 7 tenths it was {{cloud.cloudy_gt7.rr|r3}} ({{cloud.cloudy_gt7.lo|r3}} to {{cloud.cloudy_gt7.hi|r3}}; P {{cloud.cloudy_gt7.p|peq}}). The ratio of the two was {{cloud.ratio_cloudy_to_clear.rr|r3}} ({{cloud.ratio_cloudy_to_clear.lo|r3}} to {{cloud.ratio_cloudy_to_clear.hi|r3}}; P {{cloud.ratio_cloudy_to_clear.p|peq}}; Figure 1).

Without 2020 and 2021, the rate ratio for all nights was {{sensitivity.main_without_covid_years.full_moon.rr|r3}} ({{sensitivity.main_without_covid_years.full_moon.lo|r3}} to {{sensitivity.main_without_covid_years.full_moon.hi|r3}}). In those years, the ratio between the two levels of cloud cover was {{sensitivity.cloud_without_covid_years.ratio_cloudy_to_clear.rr|r3}} (P {{sensitivity.cloud_without_covid_years.ratio_cloudy_to_clear.p|peq}}). The negative binomial model gave {{sensitivity.main_negative_binomial.rr|r3}} ({{sensitivity.main_negative_binomial.lo|r3}} to {{sensitivity.main_negative_binomial.hi|r3}}). Within {{settings.near_km|f0}} km of a station, the rate ratios were {{sensitivity.cloud_within_near_km.clear_le7.rr|r3}} and {{sensitivity.cloud_within_near_km.cloudy_gt7.rr|r3}}, and their ratio was {{sensitivity.cloud_within_near_km.ratio_cloudy_to_clear.rr|r3}} (P {{sensitivity.cloud_within_near_km.ratio_cloudy_to_clear.p|peq}}). All sensitivity estimates are in the repository.

## Discussion

Night-time injury accidents in Japan were not more or less frequent on full-moon nights, and the same held under clear skies. Under heavy cloud, full-moon nights had slightly fewer accidents, but the difference from clear skies weakened when the pandemic years were left out.

The overall result differs from the increases reported for motorcycle deaths [2] and for ambulance transports in Japan [3]. Those studies counted other outcomes. The motorcycle study counted deaths, and the Japanese study counted transports at all hours rather than police-reported accidents at night. Tyndall found fewer pedestrian deaths on bright cloud-free nights [4], whereas we saw no decrease or increase under clear skies. Our outcome included all injury accidents rather than pedestrian deaths, and our cloud cover was inferred from text. These differences in outcome and measurement prevent a direct comparison, and our data cannot say which result is right.

The study used all injury accidents that the police coded as night proper in Japan over six years. It linked each accident to the cloud cover of its nearest station, and the analysis and its code were fixed before any result was computed.

This study has five main limitations. First, cloud cover was inferred from a written summary at the nearest station, not measured at the place of the accident. Such errors would pull the two cloud estimates towards each other, but restricting to accidents within {{settings.near_km|f0}} km changed little. Second, the cut-off of 7 tenths was chosen after seeing earlier results. The P value for the difference by cloud cover is therefore likely too small, by an amount we cannot estimate. Third, traffic volume and time spent outdoors were not measured. The rate ratios compare counts of accidents, not risk per distance travelled, and any change in travel on full-moon nights would be part of them. Fourth, the data were collected by the police for other purposes. The day-night and holiday codes are recorded by officers, and errors in them would pull estimates towards 1 if unrelated to the moon. Fifth, we used whole nights and did not check whether the moon was above the horizon at the time of each accident. Accidents before moonrise or after moonset were counted as full-moon accidents, which would also pull estimates towards 1.

We fitted two models and three sensitivity analyses, and we interpret single P values near 0.05 with caution. The difference by cloud cover is small and depends on a cut-off taken from earlier results, so it needs testing in other data. The findings apply to police-reported injury accidents at night in Japan.

These data give no support to a full-moon effect on night-time road injuries in Japan. The cloud-dependent pattern reported in the first version is not supported.

## Declarations

**Research conduct and use of AI:** The first version was built by the author with Claude (Anthropic) in March 2026, and analyses were added after review comments from GPT (OpenAI) and Claude. In December 2026 an audit by a ChatGPT agent and by the author with Claude found the errors listed in CORRECTIONS.md. For this version, the analysis plan was fixed on 14 December 2026 before any result was computed, and the scripts were committed before the first run (commit fd0161b). Claude (Anthropic, Claude Opus 5.5) wrote the code and drafted the text under the direction of the author, who made all decisions. DOIs of the references were checked against Crossref on 15 December 2026.

**Ethics:** This study used only accident records that the National Police Agency releases for anyone to download and reuse under its published terms [8], together with public weather summaries [9]. The records contain no names or other direct identifiers, but they describe the people involved, for example their age, so we did not regard them as information unrelated to individuals. The Ethical Guidelines for Medical and Biological Research Involving Human Subjects (2021; partially amended in 2022, 2023 and 2026) set out which research they cover [14]. Under Chapter 1, Part 3, item 1.C(i), they exclude research that uses only information whose academic value is established, that is widely used for research and that is generally available. The guidance to the Guidelines gives as an example the data that the US Centers for Disease Control and Prevention release for download for research use [15]. The author judged that the police open data fall under this item, and they have been used in peer-reviewed research [16]. No ethics committee review was therefore sought. The study was conducted in accordance with the principles of the Declaration of Helsinki where applicable.

**Author contributions (CRediT):** Mizuki Shirai: Conceptualization, Methodology, Software, Formal analysis, Data curation, Writing - original draft, Writing - review and editing.

**Conflict of interest:** The author declares no conflicts of interest per ICMJE guidelines.

**Funding:** This research received no external funding.

**Data and code availability:** The accident data are available from the National Police Agency [8] and the weather summaries from the Japan Meteorological Agency [9]. The analysis code, the input file fingerprints and all results are in the v2 folder of https://github.com/rehabilitation-collaboration/fullmoon-accident, with instructions in its README.

## References

1. Rotton J, Kelly IW. Much ado about the full moon: a meta-analysis of lunar-lunacy research. Psychol Bull. 1985;97(2):286-306. doi:10.1037/0033-2909.97.2.286
2. Redelmeier DA, Shafir E. The full moon and motorcycle related mortality: population based double control study. BMJ. 2017:j5367. doi:10.1136/bmj.j5367
3. Onozuka D, Nishimura K, Hagihara A. Full moon and traffic accident-related emergency ambulance transport: a nationwide case-crossover study. Sci Total Environ. 2018;644:801-805. doi:10.1016/j.scitotenv.2018.07.053
4. Tyndall J. Road illumination and nighttime pedestrian deaths: evidence from moonlight. Econ Transp. 2025;42:100411. doi:10.1016/j.ecotra.2025.100411
5. Shirai M. Full moon and nighttime traffic accidents in Japan: a cloud cover threshold effect revealed by 1.88 million police records. SSRN; posted 27 July 2026. Abstract 7157582. Retracted and replaced by this article.
6. Armstrong BG, Gasparrini A, Tobias A. Conditional Poisson models: a flexible alternative to conditional logistic case cross-over analysis. BMC Med Res Methodol. 2014;14:122. doi:10.1186/1471-2288-14-122
7. Janes H, Sheppard L, Lumley T. Case-crossover analyses of air pollution exposure data: referent selection strategies and their implications for bias. Epidemiology. 2005;16(6):717-726. doi:10.1097/01.ede.0000181315.18836.9d
8. National Police Agency of Japan. Traffic accident statistics open data. https://www.npa.go.jp/publications/statistics/koutsuu/opendata/index_opendata.html (files for 2019 to 2025; the 2025 file was downloaded on 14 December 2026).
9. Japan Meteorological Agency. Past weather data, daily values (weather summaries). https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php
10. Japan Meteorological Agency. Forecast terms: terms on time (in Japanese). https://www.jma.go.jp/jma/kishou/know/yougo_hp/toki.html (accessed 14 December 2026).
11. Cameron AC, Trivedi PK. Regression Analysis of Count Data. 2nd ed. Cambridge: Cambridge University Press; 2013. doi:10.1017/CBO9781139013567
12. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X
13. Benchimol EI, Smeeth L, Guttmann A, Harron K, Moher D, Petersen I, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. doi:10.1371/journal.pmed.1001885
14. Ministry of Education, Culture, Sports, Science and Technology; Ministry of Health, Labour and Welfare; Ministry of Economy, Trade and Industry. Ethical Guidelines for Medical and Biological Research Involving Human Subjects. 23 March 2021, partially amended on 10 March 2022, 27 March 2023 and 27 August 2026 (in Japanese). https://www.mhlw.go.jp/content/001743409.pdf
15. Ministry of Education, Culture, Sports, Science and Technology; Ministry of Health, Labour and Welfare; Ministry of Economy, Trade and Industry. Guidance on the Ethical Guidelines for Medical and Biological Research Involving Human Subjects. 16 April 2021 (in Japanese). https://www.mhlw.go.jp/content/000769923.pdf
16. Iizuka S, Morita S, Tsuchiya A, Miura N, Yasuoka T. Effect of spatial distance from the crash scene to a critical care center on traffic fatality rates. Tokai J Exp Clin Med. 2026;51(4):156-160. PMID 43080077.

## Tables and figures

**Table 1.** Nights, accidents and station-nights by full-moon status. Station-nights are those that informed the cloud model.

[[Table 1: ../results/table1.md]]

**Table 2.** Rate ratios for full-moon nights compared with other nights. Rate ratios are from conditional Poisson models with standard errors scaled for overdispersion; CI, confidence interval.

[[Table 2: ../results/table2.md]]

**Figure 1.** Rate ratios for full-moon nights by cloud cover at the nearest weather station, with two sensitivity analyses. Bars are 95% confidence intervals.

[[Figure 1: ../results/figure1.png]]
