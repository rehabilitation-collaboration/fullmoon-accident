# Corrections

Each row the audit asked to fix, where it was fixed, and what was done.

| Row | Where | What was done |
|---|---|---|
| sweep-B-fullmoon-01 | Fixed in the analysis | Only accidents coded as night proper are counted; the dawn code is no longer counted as night. |
| sweep-B-fullmoon-02 | Fixed in the analysis | The 2025 file is read and accidents are taken by their date, so late reports for 2024 are included. |
| sweep-B-fullmoon-03 | Fixed in the analysis | Public holidays and days before a public holiday are separate indicators. |
| sweep-B-fullmoon-04 | Fixed in the analysis | Weather summaries are split at every joining word, not once, and at then before briefly and at times, following the JMA terms; the reading rule is given in the text and in v2/README.md. |
| sweep-B-fullmoon-05 | Fixed in the analysis | Only police weather code 1 (fine, as in the NPA code sheet) is used, in the police-weather model; weekday codes are not used and weekdays come from the dates. |
| sweep-A-fullmoon-01 | Fixed in the analysis | The full moon is defined only by the lit fraction at 21:00 JST; the lunar phase windows of models M1 to M3 are dropped. |
| sweep-A-fullmoon-03 | Fixed in the analysis | Each accident is linked to the night summary of its nearest station, and the cloud model counts accidents per station and night. |
| sweep-A-fullmoon-05 | Fixed in the analysis | Distances are measured to the 48 stations that give the cloud cover. |
| sweep-C-fullmoon-01 | Fixed in the analysis | Standard errors are clustered by lunar cycle, which also covers overdispersion; this choice was made after the first results, and Table 2 also gives P values with the planned standard errors. |
| sweep-C-fullmoon-02 | Fixed in the analysis | The dispersion of the negative binomial model is estimated from the data. |
| dot-fullmoon-01 | Fixed in the analysis | Nights run from 09:00 to 09:00 JST, and all dates are JST dates. |
| dot-fullmoon-02 | Fixed in the analysis | Cloud cover is taken per station and night instead of a national daily mean of the accidents. |
| dot-fullmoon-03 | Fixed in the analysis | The full moon is fixed at 21:00 JST on the first date of each night. |
| dot-fullmoon-06 | Fixed in the analysis | Every reported number is computed by the v2 scripts and written to results.json; the stratified log-likelihoods are no longer reported. |
| kurokon-2026-12-10-04 | Fixed in the analysis | The full moon uses the lit fraction only, with no lunar age condition, as the text says. |
| sweep-D-fullmoon-02 | Fixed in the analysis | Chiba and Yamaguchi, which have no night summaries, are left out, and missing cloud values are counted in results.json. |
| sweep-D-fullmoon-03 | Fixed in the analysis | The cloud model keeps every informative stratum and reports the station-nights it drops. |
| dot-fullmoon-04 | Claim removed | The B-spline analysis is removed. |
| dot-fullmoon-05 | Claim removed | The split-sample validation is removed, and the text says that the cut-off of 7 tenths was chosen after seeing the results. |
| dot-fullmoon-08 | Claim removed | The claim that moonlight causes the pattern is removed. |
| sweep-D-fullmoon-01 | Claim removed | The analyses by accident type are removed. |
| sweep-D-fullmoon-04 | Claim removed | The claim that all sensitivity analyses confirmed the null finding is removed, and so is the effective moonlight model M4. |
| sweep-D-fullmoon-06 | Claim removed | The physical justification of the cut-off of 7 tenths is removed. |
| sweep-A-fullmoon-02 | Claim removed | The linear interaction test from model M3 is removed. |
| sweep-A-fullmoon-06 | Claim removed | The cloud cover made from police weather codes is removed. |
| sweep-E-fullmoon-01 | Claim removed | The claim that cloud cover explains the disagreement between earlier studies is removed. |
| sweep-E-fullmoon-02 | Claim removed | The title and text no longer cite all records; they give the number of night accidents analysed. |
| sweep-F-fullmoon-04 | Claim removed | The dose-response analysis is removed. |
| sweep-I-fullmoon-01 | Claim removed | The physical justification of the cut-off and the citation for it are removed. |
| sweep-I-fullmoon-03 | Corrected in the text | Tyndall is described as the study reports: pedestrian deaths per night, about 5% fewer on the brightest nights and 17% fewer under cloud-free conditions. |
| sweep-I-fullmoon-05 | Claim removed | The comparison with Cerri et al. is removed. |
| sweep-H-fullmoon-01 | Claim removed | The three hypotheses presented as planned are removed; Methods states what was planned before the results and what was changed after them. |
| sweep-F-fullmoon-01 | Corrected in the text | The text says that only injury accidents are counted and accidents with property damage only are not included. |
| sweep-F-fullmoon-02 | Claim removed | The analyses and counts by age are removed. |
| sweep-F-fullmoon-03 | Claim removed | The counts by accident type are removed. |
| sweep-I-fullmoon-02 | Claim removed | The claims of a first cloud-stratified analysis and of a critical gap are removed. |
| sweep-I-fullmoon-04 | Corrected in the text | Earlier studies are described by their own designs. |
| sweep-I-fullmoon-06 | Claim removed | The statement on urban-rural stratification is removed. |
| sweep-I-fullmoon-07 | Corrected in the text | The ethics statement cites Chapter 1, Part 3, item 1.C(i) of the Guidelines as amended in 2026, with its grounds. |
| sweep-I-fullmoon-08 | Corrected in the text | Statements about Onozuka et al. that need its full text are removed. |
| sweep-G-fullmoon-02 | Corrected in the text | The text and v2/README.md cite the JMA daily data page whose weather summaries are read. |
| sweep-G-fullmoon-04 | Corrected in the text | The text gives the versions that ran the analysis, and v2 pins all package versions in its requirements file. |
| sweep-H-fullmoon-02 | Corrected in the text | The declaration says that analyses in the first version were added after reviews by GPT and Claude. |
| sweep-A-fullmoon-07 | Corrected in the text | The text says that the moon is computed from the centre of the Earth, and the nested models are removed. |
| sweep-A-fullmoon-04 | Fixed in the analysis | The first version described a subgroup analysis by police weather as planned, although its analysis plan did not include it, and did not run it; it is now run and reported in Table 2. |
| sweep-D-fullmoon-05 | Corrected in the text | Figure 1 is in the PDF and is made by the v2 scripts. |
| kurokon-2026-12-10-03 | Fixed in the repository | The paper in v2/paper is the same file as the posted PDF, and the repository README points to it. |
| sweep-G-fullmoon-01 | Fixed in the repository | v2 lists every package it uses, with its version, in v2/requirements.txt. |
| sweep-G-fullmoon-03 | Fixed in the repository | Every number in this version is made by the v2 scripts in the repository; M4 and the police-based cloud cover are removed. |
| kurokon-2026-12-15-01 | Corrected in the text | Methods state that in the agency's definitions thin cloud (usugumori) means cloud of 9 tenths or more, so the nights the first version called moderate-to-clear include nights of thin cloud. |
