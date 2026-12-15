# Full moon and night-time injury road traffic accidents in Japan, 2019-2024: a time-stratified case-crossover study of police-reported data

Mizuki Shirai, MHS

Specified Nonprofit Corporation Rehabilitation Collaboration, Suita, Osaka, Japan

Corresponding author: Mizuki Shirai, rehabilitation.collaboration@gmail.com. ORCID: 0009-0005-3615-0670

## Notice of Retraction and Replacement

Date of this notice: 15 December 2026.

This article replaces the version posted on SSRN on 27 July 2026 (abstract 7157582), which is retracted. An audit in December 2026 found errors that changed its main conclusion. Cloud cover was one national value per night, not the cover near each accident. Standard errors ignored overdispersion. The data counted dawn accidents as dark-night accidents, missed accidents reported late for December 2024, and misread some weather summaries. With these errors corrected, neither the reported 6.1% increase on full-moon nights with little cloud nor the 8.0% decrease under heavy cloud is clearly seen. The cut-off of 7 tenths had been chosen after seeing the results; this version keeps it only to test that claim. The analysis was redone and the text rewritten. The first version is kept in the repository under the tag v1.0-as-posted, and every corrected item is listed in CORRECTIONS.md there.

End of Notice.

## Abstract

Background: Studies of the full moon and road traffic injuries disagree. The first version of this study reported opposite effects under little and heavy cloud, but contained errors.

Methods: We counted injury road traffic accidents at night proper in Japan on {{describe.nights|n}} nights from 2019 to 2024, using National Police Agency open data. Full-moon nights had at least 98% of the lunar disc lit at 21:00. Conditional Poisson models with strata of year, month and weekday compared full-moon nights with other nights. A second model compared this rate ratio between cloud cover of 7 tenths or less and above 7 tenths at the nearest of {{describe.stations|n}} weather stations. Standard errors were clustered by lunar cycle, a change made after the first results.

Results: There were {{describe.events|n}} accidents, {{main.full_moon_events|n}} of them on {{describe.full_moon_nights|n}} full-moon nights. The rate ratio for full-moon nights was {{main.full_moon.rr|r3}} (95% CI {{main.full_moon.lo|r3}} to {{main.full_moon.hi|r3}}). It was {{cloud.clear_le7.rr|r3}} ({{cloud.clear_le7.lo|r3}} to {{cloud.clear_le7.hi|r3}}) with cloud cover of 7 tenths or less and {{cloud.cloudy_gt7.rr|r3}} ({{cloud.cloudy_gt7.lo|r3}} to {{cloud.cloudy_gt7.hi|r3}}) above 7 tenths, and the ratio of the two was {{cloud.ratio_cloudy_to_clear.rr|r3}} ({{cloud.ratio_cloudy_to_clear.lo|r3}} to {{cloud.ratio_cloudy_to_clear.hi|r3}}). For this ratio, P was {{cloud.ratio_cloudy_to_clear.p|r3}}, or {{cloud.planned_se.ratio_cloudy_to_clear.p|r3}} with the planned standard errors, which ignored correlation between stations.

Conclusions: No association between full-moon nights and night-time injury accidents was seen in Japan. Whether cloud cover modifies any effect remains open: the evidence depends on how uncertainty is estimated and on a cut-off chosen after earlier results.

Keywords: full moon; road traffic accidents; cloud cover; case-crossover; Japan.

## Introduction

A meta-analysis of studies on the full moon and human behaviour found little support for lunar effects [1]. Studies of road traffic injuries point in different directions. Redelmeier and Shafir reported more motorcycle deaths on full-moon nights than on control nights one week earlier and later [2]. A nationwide time-stratified case-crossover study in Japan reported slightly more ambulance transports for road traffic crashes on full-moon nights [3]. In the United States, Tyndall counted pedestrian deaths per night [4]. Deaths were about 5% fewer at peak moonlight than on nights without moonlight, and 17% fewer at peak moonlight under cloud-free conditions. Moonlight raises light levels outdoors, which could make road users easier to see [4].

The first version of this study used police records from Japan [5]. It reported no overall association, a 6.1% increase on full-moon nights with cloud cover of 7 tenths or less, and an 8.0% decrease above 7 tenths.

We asked whether night-time injury accidents in Japan are more or less frequent on full-moon nights. To test the claim of the first version, we also asked whether any association differs by cloud cover at the weather station nearest to each accident.

## Methods

### Design and data

We used a time-stratified case-crossover design, analysed with conditional Poisson regression on counts [6,7]. Accident data were the main records of the National Police Agency open data for 2019 to 2025 [8]. The data hold one record per road traffic accident in which a person was killed or injured. Accidents with property damage only are not included. Each record has the date and time, the police day-night code, a holiday code, and the latitude and longitude. The records carry no names or other direct identifiers and are free to download. We read all seven yearly files because accidents reported late appear in the next year's file, and then selected accidents by their date. No accident appeared in two files. The report follows the STROBE and RECORD statements [9,10].

### Nights, full moon and holidays

A night ran from 09:00 to 09:00 Japan Standard Time, which gave {{describe.nights|n}} nights from 1 January 2019 to 31 December 2024. We counted accidents coded by the police as night proper. The hour after sunset and the hour before sunrise have their own codes and were not counted. A night was a full-moon night when at least 98% of the lunar disc, seen from the centre of the Earth, was lit at 21:00 on its first date. This is the definition stated in the first version, whose code had added a condition on lunar age. The police holiday code was used to mark public holidays and days before a public holiday. On {{flow.study_dates_with_mixed_holiday_codes|n}} dates the records of a single date carried different codes, and we used the code that most of them carried.

### Cloud cover

Cloud cover came from the night weather summaries (18:00 to 06:00) of the Japan Meteorological Agency daily data [11]. Of the 50 stations used in the first version, Chiba and Yamaguchi had no night summaries and were left out. Each accident with valid coordinates was linked to the nearest of the remaining {{describe.stations|n}} stations by great-circle distance and to that station's summary for the same night. No person-level data were linked. The summary text was turned into tenths with the values of the first version: 0.5 for clear (kaisei), 5.0 for fine (hare), 6.5 for thin cloud (usugumori), and 9.5 for cloudy (kumori), precipitation, fog or thunder. Parts of a summary joined by "then" (nochi) were weighted 0.5 and 0.5, by "briefly" (ichiji) 0.7 and 0.3, and by "at times" (tokidoki) 0.6 and 0.4. The compound terms "then briefly" and "then at times" took the weights of "briefly" and "at times". Unlike the first version, the text was split at "then" before "briefly" and "at times", following the agency's definitions of these terms [12]. Notes on accompanying phenomena such as thunder were removed before reading. Each part took the value of the first of these words found in it, checked in the order clear, thin cloud, fine, cloudy and then the other words, and a part with none of them made the summary missing. The resulting tenths are values of this mapping, not observations. We split cloud cover at 7 tenths only to test the claim of the first version.

### Statistical analysis

The main model counted accidents per night and compared full-moon nights with other nights in strata of year, month and weekday. It included indicators for public holidays and for days before a public holiday. The cloud model counted accidents per station and night, in strata of station, year, month and weekday. It included indicators for full moon, cloud cover above 7 tenths, their product and the two holiday terms. From it we took the rate ratio at each level of cloud cover and their ratio, which tests the difference. A third model split each night's accidents by the police weather at the scene into fine (hare), meaning cloud of about 80% or less, and other weather [8]. It used strata of weather group, year, month and weekday and an interaction of full moon with weather group. Strata with no accident or a single row carry no information and were dropped. We wrote the conditional likelihood out because a common implementation drops strata in which all counts are equal. In the tests of the repository, its estimates match those of a Poisson model with one indicator per stratum. Full-moon nights come in runs within a lunar cycle, and all stations share each night. Standard errors were therefore clustered by lunar cycle, each cycle running from one new moon to the next, with a cluster-robust sandwich estimator multiplied by G/(G-1), where G is the number of clusters [13]. Confidence intervals and P values used the t distribution with G-1 degrees of freedom. Table 2 also gives P values from two other standard errors: the planned ones, which multiplied the model variances by the Pearson dispersion and used the normal distribution, and standard errors clustered by night, which allow for correlation within a night but not between nights, with G the number of nights. Clustering by night does not apply to the main model, which has one row per night. Analyses used Python {{software.python|s}}, SciPy {{software.scipy|s}}, statsmodels {{software.statsmodels|s}} and PyEphem {{software.ephem|s}}; all package versions are listed in the repository.

### Sensitivity analyses and analysis plan

Three sensitivity analyses were carried over from the first version. The first left out 2020 and 2021, the years most affected by the COVID-19 pandemic, in both the main and the cloud model. The second fitted the main model as a negative binomial model with one indicator per stratum and its dispersion estimated from the data [14]. Its standard errors came from that model and did not allow for clustering. The third restricted the cloud model to accidents within {{settings.near_km|f0}} km of their station. The plan for this version, including the full-moon definition, the cut-off and these analyses, was fixed on 14 December 2026, and the scripts were committed before the first run (commit fd0161b). Before planning, the author had seen the results of the first version and of the audit, which included cloud estimates by nearest station. Four changes followed the first results. The negative binomial model was refitted by profile likelihood because the first fit did not converge. After review of a draft, the standard errors were changed from scaling by the Pearson dispersion to clustering by lunar cycle, standard errors clustered by night were added for comparison, and the police-weather model was added.

## Results

The seven files held {{flow.records_in_files|n}} records, and {{flow.records_in_study_nights|n}} of them fell on the study nights. Of these, {{flow.of_which_from_later_files|n}} came from the file of a later year. In all, {{flow.night_proper_code_22|n}} accidents were coded as night proper (Table 1). Of them, {{flow.night_with_place|n}} had coordinates inside a latitude and longitude box around Japan, and {{flow.night_with_place_and_station_cloud|n}} were linked to a station and night with a cloud value. The median distance from an accident to its station was {{describe.distance_km_median|f1}} km, {{describe.share_within_near_km|pct1}}% of accidents were within {{settings.near_km|f0}} km, and the farthest was {{describe.distance_km_max|f0}} km.

There were {{describe.full_moon_nights|n}} full-moon nights. Standard errors were clustered in {{main.clusters|n}} lunar cycles, including the partial cycles at the start and end of the study period. The rate ratio for full-moon nights was {{main.full_moon.rr|r3}} (95% CI {{main.full_moon.lo|r3}} to {{main.full_moon.hi|r3}}; P {{main.full_moon.p|peq}}; Table 2).

The cloud model used {{cloud.rows|n}} station-nights in {{cloud.strata|n}} informative strata. It dropped {{cloud.dropped.rows|n}} station-nights without information, which held {{cloud.dropped.events|n}} accidents. With cloud cover of 7 tenths or less, the rate ratio for full-moon nights was {{cloud.clear_le7.rr|r3}} ({{cloud.clear_le7.lo|r3}} to {{cloud.clear_le7.hi|r3}}; P {{cloud.clear_le7.p|peq}}). Above 7 tenths it was {{cloud.cloudy_gt7.rr|r3}} ({{cloud.cloudy_gt7.lo|r3}} to {{cloud.cloudy_gt7.hi|r3}}; P {{cloud.cloudy_gt7.p|peq}}), and the ratio of the two was {{cloud.ratio_cloudy_to_clear.rr|r3}} ({{cloud.ratio_cloudy_to_clear.lo|r3}} to {{cloud.ratio_cloudy_to_clear.hi|r3}}; P {{cloud.ratio_cloudy_to_clear.p|peq}}; Table 2). Figure 1 shows the two rate ratios.

The police recorded fine weather for {{police_weather.events_clear|n}} accidents and other weather for {{police_weather.events_other|n}}. The rate ratio of accident counts for full-moon nights was {{police_weather.clear.rr|r3}} ({{police_weather.clear.lo|r3}} to {{police_weather.clear.hi|r3}}) in fine weather and {{police_weather.other.rr|r3}} ({{police_weather.other.lo|r3}} to {{police_weather.other.hi|r3}}) in other weather. The ratio of the two was {{police_weather.ratio_other_to_clear.rr|r3}} ({{police_weather.ratio_other_to_clear.lo|r3}} to {{police_weather.ratio_other_to_clear.hi|r3}}; P {{police_weather.ratio_other_to_clear.p|peq}}; Table 2). For the cloud and police-weather models, the P values differed by how the standard errors were estimated (Table 2).

Table 2 also gives the sensitivity analyses. Without 2020 and 2021, the ratio between the two levels of cloud cover was {{sensitivity.cloud_without_covid_years.ratio_cloudy_to_clear.rr|r3}} ({{sensitivity.cloud_without_covid_years.ratio_cloudy_to_clear.lo|r3}} to {{sensitivity.cloud_without_covid_years.ratio_cloudy_to_clear.hi|r3}}). Within {{settings.near_km|f0}} km of a station, it was {{sensitivity.cloud_within_near_km.ratio_cloudy_to_clear.rr|r3}} ({{sensitivity.cloud_within_near_km.ratio_cloudy_to_clear.lo|r3}} to {{sensitivity.cloud_within_near_km.ratio_cloudy_to_clear.hi|r3}}). The negative binomial model gave {{sensitivity.main_negative_binomial.rr|r3}} ({{sensitivity.main_negative_binomial.lo|r3}} to {{sensitivity.main_negative_binomial.hi|r3}}; P {{sensitivity.main_negative_binomial.p|peq}}) for all nights.

## Discussion

No association between full-moon nights and the number of night-time injury accidents was seen in Japan, and the confidence interval excludes all but small differences in either direction. By cloud cover and by police weather at the scene, the confidence intervals for the rate ratios and for their ratios included 1, but the P values for the differences depended on how the standard errors were estimated (Table 2). Because the cut-off came from the first version's results, these data cannot settle whether cloud modifies any full-moon effect.

The overall result differs from the increases reported for motorcycle deaths [2] and for ambulance transports in Japan [3]. Those studies counted deaths among motorcyclists and transports for road traffic crashes, not police-reported injury accidents at night. Tyndall found fewer pedestrian deaths on bright nights, and more so on cloud-free nights [4]. Our cut-off of 7 tenths does not single out cloud-free nights, our outcome included all injury accidents, and our cloud cover was inferred from text, so the two results cannot be compared directly.

Compared with the first version, this analysis linked each accident to the cloud cover of its nearest station rather than to a national daily mean. Its standard errors allowed for correlation between stations and between nights of the same lunar cycle.

This study has five main limitations. First, cloud cover was inferred from a written summary at the nearest station, not measured at the place and time of the accident. The summaries cover 18:00 to 06:00, while some accidents coded as night proper fall outside these hours on winter evenings. If such errors are unrelated to the moon, they would tend to pull the two cloud estimates towards each other, which we did not check. Restricting to accidents within {{settings.near_km|f0}} km addressed distance only, and the other sources of error were not checked. Police weather is recorded only for accidents, so its model compares counts of accidents under each weather, not rates on clear or cloudy nights. Police weather may also depend on the moon, because clear skies are easier to see on bright nights. If so, full-moon nights would tend to be recorded as fine more often, raising the rate ratio in fine weather and lowering it in other weather, which we did not check. Second, the cut-off of 7 tenths was chosen after seeing the results of the first version. If the first version picked the cut-off that gave the largest difference, the P value for the difference by cloud cover would tend to be too small, by an amount we cannot estimate. Third, traffic volume and time spent outdoors were not measured. The rate ratios compare counts of accidents, not risk per distance travelled, and any change in travel on full-moon nights would be part of them. Fourth, the data were collected by the police for other purposes and were not checked against other sources. If wrong day-night codes are unrelated to the moon, accidents outside the night would tend to dilute any night-time association, which we did not check. Wrong holiday codes would leave the adjustment for holidays incomplete. Fifth, exposure was coarse. We used whole nights without checking whether the moon was above the horizon at each accident, and the other nights included bright nights just short of a full moon. If any effect depends on bright moonlight at the time of the accident, both would tend to dilute it, which we did not check.

The findings apply to police-reported injury accidents at night in Japan. Whether cloud modifies a full-moon effect needs testing in other data with a cut-off fixed in advance.

## Declarations

**Research conduct and use of AI:** The first version was built by the author with Claude (Anthropic) in March 2026, and analyses were added after review comments from GPT (OpenAI) and Claude. In December 2026 an audit by a ChatGPT agent and by the author with Claude found the errors listed in CORRECTIONS.md. The plan of this version and the changes made after its first results are described in Methods. Claude (Anthropic, Claude Opus 5.5) wrote the code and drafted the text under the direction of the author, who made all decisions. Drafts were reviewed by separate instances of Claude and of GPT. DOIs and PMIDs of the references were checked against Crossref, PubMed and Europe PMC on 15 December 2026.

**Ethics:** This study used only accident records that the National Police Agency releases for anyone to download and reuse under its published terms [8], together with public weather summaries [11]. The records contain no names or other direct identifiers, but they describe the people involved, for example their age, so we did not regard them as information unrelated to individuals. The Ethical Guidelines for Medical and Biological Research Involving Human Subjects (2021; partially amended in 2022, 2023 and 2026) set out which research they cover [15]. Under Chapter 1, Part 3, item 1.C(i), they exclude research that uses only information whose academic value is established, that is widely used for research and that is generally available. The guidance to the Guidelines gives as an example the data that the US Centers for Disease Control and Prevention release for download for research use [16]. The author judged that the police open data fall under this item, and they have been used in peer-reviewed research [17]. No ethics committee review was therefore sought. The study was conducted in accordance with the principles of the Declaration of Helsinki where applicable.

**Author contributions (CRediT):** Mizuki Shirai: Conceptualization, Methodology, Software, Formal analysis, Data curation, Writing - original draft, Writing - review and editing.

**Conflict of interest:** The author declares no conflicts of interest per ICMJE guidelines.

**Funding:** This research received no external funding.

**Data and code availability:** The accident data are available from the National Police Agency [8] and the weather summaries from the Japan Meteorological Agency [11]. The analysis code, the input file fingerprints and all results are in the v2 folder of https://github.com/rehabilitation-collaboration/fullmoon-accident, with instructions in its README.

## References

1. Rotton J, Kelly IW. Much ado about the full moon: a meta-analysis of lunar-lunacy research. Psychol Bull. 1985;97(2):286-306. doi:10.1037/0033-2909.97.2.286
2. Redelmeier DA, Shafir E. The full moon and motorcycle related mortality: population based double control study. BMJ. 2017;359:j5367. doi:10.1136/bmj.j5367
3. Onozuka D, Nishimura K, Hagihara A. Full moon and traffic accident-related emergency ambulance transport: a nationwide case-crossover study. Sci Total Environ. 2018;644:801-805. doi:10.1016/j.scitotenv.2018.07.053
4. Tyndall J. Road illumination and nighttime pedestrian deaths: evidence from moonlight. Econ Transp. 2025;42:100411. doi:10.1016/j.ecotra.2025.100411
5. Shirai M. Full moon and nighttime traffic accidents in Japan: a cloud cover threshold effect revealed by 1.88 million police records. SSRN; posted 27 July 2026. Abstract 7157582. Retracted and replaced by this article.
6. Armstrong BG, Gasparrini A, Tobias A. Conditional Poisson models: a flexible alternative to conditional logistic case cross-over analysis. BMC Med Res Methodol. 2014;14:122. doi:10.1186/1471-2288-14-122
7. Janes H, Sheppard L, Lumley T. Case-crossover analyses of air pollution exposure data: referent selection strategies and their implications for bias. Epidemiology. 2005;16(6):717-726. doi:10.1097/01.ede.0000181315.18836.9d
8. National Police Agency of Japan. Traffic accident statistics open data. https://www.npa.go.jp/publications/statistics/koutsuu/opendata/index_opendata.html (files for 2019 to 2025; the 2025 file was downloaded on 14 December 2026).
9. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X
10. Benchimol EI, Smeeth L, Guttmann A, Harron K, Moher D, Petersen I, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. doi:10.1371/journal.pmed.1001885
11. Japan Meteorological Agency. Past weather data, daily values (weather summaries). https://www.data.jma.go.jp/obd/stats/etrn/view/daily_s1.php
12. Japan Meteorological Agency. Forecast terms: terms on time (in Japanese). https://www.jma.go.jp/jma/kishou/know/yougo_hp/toki.html (accessed 14 December 2026).
13. Cameron AC, Miller DL. A practitioner's guide to cluster-robust inference. J Hum Resour. 2015;50(2):317-372. doi:10.3368/jhr.50.2.317
14. Cameron AC, Trivedi PK. Regression Analysis of Count Data. 2nd ed. Cambridge: Cambridge University Press; 2013. doi:10.1017/CBO9781139013567
15. Ministry of Education, Culture, Sports, Science and Technology; Ministry of Health, Labour and Welfare; Ministry of Economy, Trade and Industry. Ethical Guidelines for Medical and Biological Research Involving Human Subjects. 23 March 2021, partially amended on 10 March 2022, 27 March 2023 and 27 August 2026 (in Japanese). https://www.mhlw.go.jp/content/001743409.pdf
16. Ministry of Education, Culture, Sports, Science and Technology; Ministry of Health, Labour and Welfare; Ministry of Economy, Trade and Industry. Guidance on the Ethical Guidelines for Medical and Biological Research Involving Human Subjects. 16 April 2021, partially revised on 6 June 2022, 17 April 2023, 1 April 2024 and 30 November 2026 (in Japanese). https://www.mhlw.go.jp/content/001774159.pdf (accessed 15 December 2026).
17. Iizuka S, Morita S, Tsuchiya A, Miura N, Yasuoka T. Effect of spatial distance from the crash scene to a critical care center on traffic fatality rates. Tokai J Exp Clin Med. 2026;51(4):156-160. PMID 43080077.

## Tables and figures

**Table 1.** Nights, accidents and station-nights by full-moon status. Station-nights are those that informed the cloud model.

[[Table 1: ../results/table1.md]]

**Table 2.** Rate ratios for full-moon nights compared with other nights, from conditional Poisson models. Rate ratios and 95% confidence intervals (CI) use standard errors clustered by lunar cycle. P values are given with these standard errors (by cycle), with the planned standard errors (planned) and with standard errors clustered by night (by night), as described in Methods. n/a, not applicable: the main model has one row per night.

[[Table 2: ../results/table2.md]]

**Figure 1.** Rate ratios for full-moon nights by cloud cover at the nearest weather station, with two sensitivity analyses. Bars are 95% confidence intervals.

[[Figure 1: ../results/figure1.png]]
