# Literature review: prior work on SoccerMon and the position of this project

**Scope.** The dataset's own publication, peer-reviewed articles that use SoccerMon, preprints (arXiv), graduate theses and open-source GitHub projects. Section 5 describes how the search was carried out and where its limits lie.

---

## 1. Summary

**Relation to the dataset paper.** The paper that introduces SoccerMon (Midoglu et al., 2024) is a *data descriptor*. It describes the data, reports record counts and an inter-item correlation matrix, notes that a substantial share of wellness reports is missing, and runs a single illustrative experiment (LSTM readiness forecasting, 80/20 split, MSE ≈ 0.7). This project asks different questions: how well the questionnaire *measures*, why reports go missing, how inter-item relationships differ *between* and *within* players, and how much a readiness-forecasting result depends on the *validation scheme*. None of these analyses appears in the dataset paper.

**Relation to later work.** Most of the SoccerMon studies screened use the wellness scores as **input features** for injury, readiness or load prediction. We found no study that systematically audits the response properties of the scores themselves (response styles, item-level variability, the correlates of missing reports). One study (Section 3.3) reports restricted dispersion for two items and item-level ICCs as by-products of a prediction analysis. Components of this project that others have already addressed are listed separately in Section 4.1.

---

## 2. The dataset paper

**Midoglu et al. (2024), *Scientific Data* 11, 553**

| Covered by the paper | Not covered by the paper |
|---|---|
| Two teams, two seasons; 33,849 subjective and 10,075 GPS reports | Measurement quality of the wellness items |
| 17,002 wellness reports (11,026 Team A, 5,976 Team B); missing data described as substantial | What missingness is associated with |
| Inter-item correlation matrix (single level) | Separation of within-player and between-player associations |
| Illustrative experiment: LSTMPlus, previous 7 days → next-day readiness, trained on the whole team, 80/20 split, MSE ≈ 0.7 | Whether the split was chronological or random; whether a baseline was used |
| Textual scale descriptions and PmSys screenshots (Figure 2): readiness 1 = "Not ready at all" … 10 = "Can't wait!"; fatigue 1 = "Very tired" … 5 = "Very fresh"; sleep quality 1 = "Insomnia" … 5 = "Excellent sleep" | Scale direction in the text: direction can be read only from the screenshots, which do not include mood, muscle soreness or stress. Table 1 lists stress as 1–10, whereas the main text puts it among the items reported on a 1–5 scale |

---

## 3. Studies using SoccerMon

### 3.1 Work by the group that collected the data (Simula / SimulaMet)

| Study | Content | Note |
|---|---|---|
| Wiik et al. (2019), CBMI | LSTM forecasting of positive and negative readiness peaks from PmSys data (two Norwegian teams, 2017 and 2018) | Pre-SoccerMon PmSys data. Table I gives the anchors of the five 1–5 wellness items and is the original source of the scale table reproduced by Jarmann (2023). Missing values were neither imputed nor removed; models were trained either on the rest of the team or on earlier data from the same player |
| Ragab (2022), OsloMet MSc thesis | LSTM readiness forecasting; univariate, multi-step | Source of the experiment in the dataset paper |
| Kulakou, Ragab, Midoglu et al. (2022), *Engineering Proceedings* 18(1):37 | Readiness forecasting with 13 time-series models; univariate models outperform multivariate ones; best MSE ≈ 1.19; team-level training generally beats per-player training | Split method not reported; no naive baseline |
| Hoel (2023), UiO MSc thesis | Feature extraction and visualisation from GPS data | GPS-focused |
| Jarmann (2023), UiO MSc thesis | Injury risk factors via survival analysis (self-reported load and wellness, women's teams) | Tabulates the anchors of the five 1–5 wellness items (Table 2.1, after Wiik et al. 2019). Fills missing wellness values with 0, a value outside the scale, and notes as a limitation that this may produce artificially low values; does not test why reports are missing |

### 3.2 Injury prediction

| Study | Content | Validation |
|---|---|---|
| **SoccerGuard** (arXiv 2411.08901, 2024) | Injury-prediction framework for women's football using wellness, load and match statistics; 37 players | — |
| **Catterall, Midoglu and Lynch** (arXiv 2601.19479, 2026) | Time-to-injury forecasting with DeepHit; three imputation strategies | Chronological and leave-one-player-out |
| **Chatzidimitriou and Tserpes** (arXiv 2609.03790, 2026) | Linking minute-level monitoring data to session-level injury labels; Team A 2020, 27 athletes | Athlete-disjoint validation, clustered bootstrap |
| **Liu and Li** (*PLOS ONE* 21(11): e0362663, November 2026) | Within-player load deviations and load × wellness interactions in relation to lower-limb pain; pre-registered on OSF; Firth logistic regression, mixed models, player-clustered bootstrap | — |

**Liu and Li (2026) overlap most with this project**, on three points:

1. **The zero-load problem.** They document that load is recorded as 0 on days without a logged session, so a rest day cannot be told apart from an unlogged training day. For this reason they could not run one of their pre-registered sensitivity analyses.
2. **Scale direction.** Citing the PmSys screenshot in the dataset paper, they report that a higher fatigue score means "fresher"; citing Jarmann (2023), they report that a soreness score of 5 means "feeling great".
3. **Within-player approach.** They convert load and wellness to within-player z-scores. They do not, however, estimate the between-player coefficient separately, and they do not examine the measurement quality of the wellness items (variability, repeated answers, ICC). Missing data are handled with complete-case analysis and weighting; the association between missingness and load is not tested.

### 3.3 Readiness and performance prediction

| Study | Content | Validation | Baselines |
|---|---|---|---|
| **Long, Li and Zhang** (*PLOS ONE* 21(9): e0358036, September 2026) | Classification of next-day readiness *decline* (player-specific 0.5 SD); added value of load and wellness over readiness alone (AUC 0.70 → 0.76); calibration | Train 2020, test 2021; also athlete-grouped and leave-one-team-out | "Today's readiness" model only; no previous-value or player-mean baseline |
| **Aikeremu et al.** (*International Journal of Clinical and Health Psychology* 26: 100727, 2026) | Whether wellness and load indicators on the day before a match predict below-baseline self-rated match performance (team, offensive, defensive); two clubs, 2020 and 2021 seasons | Repeated player-grouped cross-validation; also leave-one-player-out, 2020 → 2021 and leave-one-club-out | Seven-day wellness mean, threshold and prevalence baselines |
| Baimet, MSc thesis (GitHub, R) | Next-day readiness classification, SHAP, readiness versus match performance, CLARA clustering | Chronological | — |

**Long et al. (2026) are closest to the prediction part of this project (S4).** The difference lies in the aim. Long et al. use appropriate validation (temporal, athlete-grouped, leave-one-team-out) to measure what a model adds. This project measures how much *the choice of validation scheme itself* changes the result: it places a random split next to the stricter schemes and compares every model with naive baselines such as the previous value and the seven-day mean. Long et al. do not report a comparison with a random split. They state that the missingness mechanism could not be identified, and they do not address measurement quality or the within/between decomposition.

**Aikeremu et al. (2026) are the closest study on measurement quality.** Their aim is performance prediction, but as a by-product they observe restricted dispersion in the mood and stress items (noting that this may reflect stable states, use of the scale anchors or social desirability, and that the data cannot tell these apart), report item-level ICCs and decompose within- and between-player variance. They use complete-case analysis without examining the missingness mechanism, and do not validate the wellness items against an external criterion. They note but do not resolve the 1–5 versus 1–10 inconsistency in the stress scale. The difference is one of scope: this project treats measurement properties as the primary question and examines them systematically for every item and every player.

### 3.4 Methods and load-classification studies using SoccerMon as example data

| Study | Content |
|---|---|
| **Mu et al.** (*BMC Sports Science, Medicine and Rehabilitation* 18: 602, 2026) | Federated learning (FedAvg, FedProx) achieving load-risk classification equivalent to centralised training; 50 players; 21 features (7 load, 7 wellness, 7 missingness indicators); target: three classes of the mean ACWR over the next seven days; compared with a naive persistence baseline. Missingness indicators are included on the assumption that missingness may carry information, an assumption that is not tested; load features alone perform as well as the full feature set |
| **Lee** (arXiv 2608.06290, 2026) | "Latent Memory Table": representation learning that summarises an athlete's history; SoccerMon case study |
| **Sahdra, Yacef, Lee and Kay** (arXiv 2610.41226, 2026) | Comparison of six imputation methods on long-term athlete self-monitoring data; SoccerMon is one of the datasets in the appendix (51% missing at daily resolution) |

### 3.5 Open-source GitHub projects

| Repository | Content | Relation to this project |
|---|---|---|
| `varunrout/player-availability-analysis` | Injury risk; pre-registration, leakage audit, unseen-player tests; ICC (fatigue 28.2%, readiness 33.5%) | ICC values independently reproduced in this project |
| `zacfrappier/SoccerMon-Injury-Prediction` | Injury prediction, missing-data and calendar checks | Description of missing data |
| `Clement0242/athlete-data-governance` | Governed data warehouse in dbt and DuckDB with 108 quality rules. Findings: heart rate stuck at 82 bpm, provider daily load disagreeing with session reports (3 players, 110 days), players anonymised twice under different codes, and "no session" and "no report" both recorded as 0 | Zero-load problem; data-quality auditing approach (wellness response styles not examined) |
| `longhj-sd/soccer-readiness-decline-monitoring` | Code for Long et al. (2026) | Close to S4 |
| `Baimet/msc-athlete-monitoring-dissertation` | MSc thesis code (R) | Readiness prediction |
| `prithvi-kaizen/Athlete-Load` | Explainable injury-risk dashboard; chronological 70/15/15 split | — |
| `Svetlana2006/Athlete-Injury-Prediction` | Injury-prediction prototype; Transformer and AutoGluon experiments | — |
| `vaggoulas149/minute-level-injury-risk-monitoring` | Code for Chatzidimitriou and Tserpes (2026) | — |
| `Julie-Landrevie/vestiaire-metrics` | GPS analysis with female-specific speed thresholds; flags a player with no reported session as "rest or forgotten?" rather than "low load" | Aware of the zero-load problem |

---

## 4. Contribution of this project

### 4.1 Elements already present in earlier work

The following are not claimed as original contributions.

| Topic | Source |
|---|---|
| Zero load being indistinguishable from "no session", so that rest days cannot be identified | Liu and Li (2026); `Clement0242/athlete-data-governance`; `vestiaire-metrics` |
| Within-player standardisation | Liu and Li (2026); `Athlete-Load` (28-day z-scores) |
| Temporal and athlete-grouped validation | Long et al. (2026); Catterall et al. (2026); `varunrout` |
| ICC for fatigue and readiness | `varunrout` (the same values were obtained independently here); ICC and within/between variance decomposition for all seven wellness items in a different, narrower sample of pre-match records: Aikeremu et al. (2026) |
| Restricted dispersion in mood and stress (cause not identifiable) | Aikeremu et al. (2026) |
| Player-grouped validation that respects the within/between distinction | Aikeremu et al. (2026) |
| Missingness indicators as model inputs | Mu et al. (2026) |
| Pre-registered analysis on SoccerMon | Liu and Li (2026, OSF); `varunrout` |
| Direction of readiness, fatigue and sleep quality | Dataset paper, Figure 2 (screenshots) |
| Direction and anchors of all five 1–5 items | Wiik et al. (2019), Table I; reproduced by Jarmann (2023), Table 2.1 |

### 4.2 Elements not found in the sources screened

| Contribution | Rationale |
|---|---|
| **Item- and player-level response properties:** within-player SD, normalised entropy, modal share, straight-lined days, copied days, longest run of the same value | The studies screened do not systematically measure how much information the wellness answers carry. Liu and Li (2026) and Long et al. (2026) state that they did not do so; Aikeremu et al. (2026) observe restricted dispersion for mood and stress only and cannot identify its cause. Finding: 31% of players give near-constant answers on the stress item, compared with 4% on fatigue. That stress carries the least information is consistent with the observation of Aikeremu et al. |
| **Exploratory analysis of the correlates of missingness (D5):** no association between previous-day load intensity and reporting; missingness is concentrated after days with neither a report nor a logged session (88% versus 21%) | Long et al. (2026) state that the mechanism could not be identified and Liu and Li (2026) that they did not test it. Aikeremu et al. (2026) use complete-case analysis without examining the mechanism, Mu et al. (2026) include missingness indicators without testing them, and Jarmann (2023) lists possible causes (season length, team transfers, the burden of daily reporting, reporting only on training and match days) without testing them. The zero-load problem itself is known; the contribution here is to account for it and describe what missingness is associated with |
| **Two-level correlations for all 21 item pairs:** between-player associations are much stronger than within-player ones (e.g. fatigue–soreness 0.86 versus 0.33); response style and the ecological fallacy | The dataset paper reports a single-level correlation matrix. Aikeremu et al. (2026) decompose variance with ICCs but do not estimate inter-item associations separately at the two levels; the other studies do not separate the levels |
| **Validation ladder:** the same model evaluated side by side under random, chronological, rolling-origin, leave-one-player-out and leave-one-team-out validation, against previous-value and seven-day-mean baselines | Studies with appropriate validation exist, but none combines a comparison with a random split and a comparison with naive baselines. Finding: ridge regression is not meaningfully better than the seven-day mean |
| **Leak demonstration (exploratory):** a deliberately planted player-level leak cannot show under a random split, which cannot evaluate player-level information, but raises skill by 0.057 under leave-one-player-out | No such demonstration on these data has been found |
| **Pre-specified workflow with an AI coding agent:** governance rules (`AGENTS.md`), owner-only tests and an append-only run log | A methodological rather than a scientific contribution |

### 4.3 Positioning statement

> Studies on SoccerMon have largely used the wellness scores as prediction inputs; one touches on their measurement properties as a by-product. This project describes the response properties of the same scores, the correlates of missing reports and their associations at two levels systematically and quantitatively; among the sources screened, we found no study that does this. It also shows with naive baselines how much the choice of validation scheme changes a readiness-forecasting result. The zero-load problem in the dataset was documented earlier by Liu and Li (2026); this project accounts for it when examining the missingness mechanism.

---

## 5. Search method and limitations

### 5.1 Search method

1. **Dataset paper.** The publisher's page was examined directly, including Table 1 and the PmSys screenshots in Figure 2.
2. **Citation screening.** The 22 records citing the dataset paper in the Semantic Scholar index were screened by title and abstract. Records on GPS, video or event data, on other sports or on generic sensor applications were excluded; those concerning wellness, readiness, injury or load data were examined.
3. **Additional sources.** arXiv, PubMed Central, publisher pages, thesis repositories and GitHub were searched.

### 5.2 Limitations

- **Scale direction.** The direction of readiness, fatigue and sleep quality is confirmed by the dataset paper's Figure 2. The screenshots do not include mood, soreness or stress; for these three items the anchors are known only from a secondary source, Wiik et al. (2019, Table I), which documents an earlier (2017–2018) deployment of the same app rather than SoccerMon itself. The wording of one anchor differs slightly between the app screens and that table (sleep quality 5: "Excellent sleep" on screen, "Very restful" in the table) while the direction is the same. **On the stress item a high score means less stress** (1 = "Highly stressed", 5 = "Very relaxed"), the opposite of what the item name suggests, and this must be kept in mind when interpreting it.
- **Instrument (added in D13).** The five 1–5 items closely resemble the McLean et al. (2010) wellness questionnaire (same constructs, 1 = worst to 5 = best). This resemblance is consistent with the direction recorded in deviations D8–D9 of the analysis plan; it does not document the app's own anchors. The description of 3 as "normal" comes from the dataset paper, not from McLean et al., whose questionnaire labels 3 as "normal" only for fatigue, soreness and stress. Sport-science sources on these questionnaires that were not part of the SoccerMon screening (Saw et al. 2015b, 2016; Jeffries et al. 2020; Thorpe et al. 2016; McQuilliam et al. 2025) are summarised in [`prior_work.md`](prior_work.md).
- **Citation coverage.** Citations were screened in one index (the publisher's page shows 25 citations). Work that cites only the Zenodo record and not the paper, and work indexed only in Google Scholar or Scopus, may have been missed, particularly conference papers and theses.
- **MSE comparison.** The MSE in the dataset paper (≈ 0.7) differs from the best MSE in Kulakou et al. (2022) (≈ 1.19). The best model in this project lies at 0.90–1.13 (corrected in D13; previously given as 0.90–1.07). Because the set-ups differ, these values are given as context only.

---

## References

- Midoglu, C. et al. (2024). A large-scale multivariate soccer athlete health, performance, and position monitoring dataset. *Scientific Data*, 11, 553. https://doi.org/10.1038/s41597-024-03386-x
- Aikeremu, A. et al. (2026). Limited prediction of self-rated performance in elite female footballers. *International Journal of Clinical and Health Psychology*, 26, 100727. https://doi.org/10.1016/j.ijchp.2026.100727
- Mu, C. et al. (2026). Federated learning for privacy-preserving collaborative health risk classification using wearable sensor data: validation study with elite football training load monitoring. *BMC Sports Science, Medicine and Rehabilitation*, 18, 602. https://doi.org/10.1186/s13102-026-02020-0
- Wiik, T. et al. (2019). Predicting peek [sic] readiness-to-train of soccer players using long short-term memory recurrent neural networks. *International Conference on Content-Based Multimedia Indexing (CBMI)*. https://doi.org/10.1109/CBMI.2019.8877406
- Jarmann, A. L. (2023). *Identifying Injury Risk Factors for Elite Soccer Teams Using Survival Analysis* (MSc thesis, University of Oslo). https://hdl.handle.net/10852/103907
- Kulakou et al. (2022). *Engineering Proceedings*, 18(1), 37. https://www.mdpi.com/2673-4591/18/1/37
- Ragab, N. (2022). *Soccer athlete performance prediction using time series analysis* (MSc thesis, OsloMet). https://oda.oslomet.no/oda-xmlui/handle/11250/3017375
- Hoel, L. (2023). MSc thesis, University of Oslo. https://home.simula.no/~paalh/students/LarsHoel-UiO.2023.pdf
- Bartels, F. et al. (2024). SoccerGuard: Investigating injury risk factors for professional soccer players with machine learning. arXiv:2411.08901. https://arxiv.org/abs/2411.08901
- Catterall, V., Midoglu, C. and Lynch, S. (2026). Time-to-injury forecasting in elite female football: a DeepHit survival approach. arXiv:2601.19479. https://arxiv.org/abs/2601.19479
- Chatzidimitriou and Tserpes (2026). arXiv:2609.03790. https://arxiv.org/abs/2609.03790
- Lee (2026). Learning latent memory states from longitudinal athlete monitoring data. arXiv:2608.06290. https://arxiv.org/abs/2608.06290
- Sahdra, Yacef, Lee and Kay (2026). arXiv:2610.41226. https://arxiv.org/abs/2610.41226
- Long, H., Li, L. and Zhang, L. (2026). *PLOS ONE*, 21(9), e0358036. https://doi.org/10.1371/journal.pone.0358036
- Liu, Y. and Li, H. (2026). *PLOS ONE*, 21(11), e0362663. https://doi.org/10.1371/journal.pone.0362663
- GitHub repositories: https://github.com/varunrout/player-availability-analysis, https://github.com/zacfrappier/SoccerMon-Injury-Prediction, https://github.com/Clement0242/athlete-data-governance, https://github.com/longhj-sd/soccer-readiness-decline-monitoring, https://github.com/Baimet/msc-athlete-monitoring-dissertation, https://github.com/prithvi-kaizen/Athlete-Load, https://github.com/Svetlana2006/Athlete-Injury-Prediction, https://github.com/vaggoulas149/minute-level-injury-risk-monitoring, https://github.com/Julie-Landrevie/vestiaire-metrics
