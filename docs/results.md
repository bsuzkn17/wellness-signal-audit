# Results: what does "I'm tired" measure?

**Data:** SoccerMon subjective archive (`subjective.zip`, MD5 `a3e86aeca611f77c9331a535eae00bf7`), CC BY 4.0
**Dates:** S1–S4 first run on 11 December 2026 (self-reported; the earlier history is not public); all outputs regenerated in this repository on 14 December 2026 (latest at commit `d48b432`) with identical numbers; S5 run on 14 December 2026.
**Scope:** Analyses pre-specified in [`analysis_plan.md`](../analysis_plan.md) (S1–S4; S5 specified in D7 after S1–S4 had been seen but before it was run) and clearly labelled exploratory analyses (D5). "Pre-specified" means written and dated by the author before the analysis was run; the plan was not filed with an external registry.
**Reproduction:** see the README. Repeated runs produced identical numbers.

---

## 0. Key findings

1. **The data pass the integrity, schema and count checks.** Integrity, schema and counts agree with the paper (50 players, 17,008 report days). The paper's Table 1 lists stress as 1–10, whereas the main text puts it among the items reported on a 1–5 scale; the data are 1–5.
2. **How much answers vary differs sharply by item.** On stress, 31% of players give almost the same answer every day; on fatigue and soreness the figure is 2–4%. These indices describe how responses are distributed; they are not measures of reliability or validity.
3. **The pre-specified missingness model cannot be read as a load effect.** It found reporting more likely after a day with higher logged load (+0.249), but load here is session RPE that players log in the same app, and a day with no session is recorded as zero load, so rest and non-use look the same. In exploratory analyses (D5), reporting was not associated with the intensity of logged load, and missing reports clustered after days with neither a report nor a logged session.
4. **Between-player associations are much stronger than within-player ones.** Fatigue and soreness, for example, correlate at r = 0.86 across player means but at r = 0.33 within a player from day to day.
5. **In readiness forecasting, the optimism created by a random split is small in these data.** A simple 7-day mean performs as well as ridge regression; gradient boosting improves on it by 3.5–8.9% under V1–V5 but by only 0.3% when transferred to the other team (V6). In an exploratory check, a deliberately planted leak was invisible under a random split and clearly visible when a player was held out.
6. **S5 (pre-specified): the primary comparison is inconclusive.** The difference in gradient boosting's skill over the 7-day mean between the least and the most variable third of players was −0.070 under both schemes, with intervals that include zero (about 16 players per group). Descriptively, the models beat the 7-day mean only in the most variable group; in the least variable group they were not shown to beat it.

---

## 1. Day-1 check (Go/No-Go)

| Check | Result |
|---|---|
| Integrity (MD5) | Pass |
| Licence | No separate licence file in the archive; the Zenodo record and the paper state CC BY 4.0 |
| Schema | Pass: the seven wellness files share the same player set and date index |
| Value ranges | All 1–5 items within 1–5, readiness 1–10, stress **1–5**; no out-of-scale or fractional values. Sleep duration 1–12 hours (fractional values, as expected for hours). The automated report rates this check UNCLEAR because the documented stress range is inconsistent |
| Counts | 50 players (27 + 23), 17,008 report days (paper: 17,002) |
| Scale direction | Readiness documented (higher = more ready); other 1–5 items unclear at the time of the check (see the update below and Section 7) |

*Update (14 December 2026):* Figure 2 of the dataset paper (PmSys screenshots) shows the direction directly for fatigue (1 = "Very tired", 5 = "Very fresh") and sleep quality (1 = "Insomnia", 5 = "Excellent sleep"). The screenshots do not include mood, soreness or stress, but Wiik et al. (2019, Table I) give the direction of all five 1–5 items for the same app. On stress, 1 = "Highly stressed" and 5 = "Very relaxed", so **a higher score means less stress**. The Go decision is unaffected.

**Decision: GO.** The 1–5 stress scale was recorded in the plan as deviation D4 before any analysis was run.

---

## 2. S1 — How much do the answers vary?

The indices below describe how each player's responses are distributed (within-player spread, entropy, modal share, runs). They are not measures of reliability or validity: low variability can reflect a genuinely stable state as well as habitual answering, and nothing in these data separates the two. Results are based on the 49 players with at least 30 reports (median coverage during the active period: 74%).

| Item | Median within-player SD | Players with SD < 0.25 | Median normalised entropy | Median modal share | Median longest run of the same value (days) |
|---|---|---|---|---|---|
| Fatigue | 0.53 | 4% | 0.46 | 69% | 19 |
| Mood | 0.45 | 12% | 0.37 | 79% | 37 |
| Sleep quality | 0.62 | 2% | 0.55 | 63% | 19 |
| Soreness | 0.57 | 2% | 0.49 | 60% | 18 |
| **Stress** | **0.44** | **31%** | **0.34** | **81%** | **50** |
| Readiness (1–10) | 1.07 | threshold not applied | 0.60 | 46% | 9 |

**Sensitivity (SD threshold):** with thresholds of 0.10 / 0.25 / 0.35 / 0.50, the share of players with near-constant answers is 8% / 31% / 41% / 61% for stress and 0% / 4% / 18% / 37% for fatigue. The ranking does not depend on the threshold: stress and mood are the items that vary least.

**Day-level response styles (days on which all five 1–5 items were answered):**
- Days with the same score on all five items ("straight-lining"): median **22%** per player; for **8** of 49 players, more than half of all days.
- Days on which every answer is identical to the previous day ("copied" days): median **17%**; more than half of all days for **7** players.

**Interpretation:** Saw et al. (2015), interviewing athletes, coaches and sport-science staff, describe a "normalization of responses" in which athletes repeat the same answers. The patterns above are consistent with that description and differ strongly between items, but they cannot show its cause. Because the scale anchors put 3 = "Normal" and all five items run in the same direction, a day scored 3 on every item is also a plausible honest answer. For a third of the players the stress item almost never moves, so it adds little to routine day-to-day variation; a change away from a player's stable baseline may still be meaningful, which these data cannot test. Indices of careless or invariant responding are discussed by Meade and Craig (2012) and Curran (2016).

---

## 3. S2 — Are missing reports random?

### 3.1 Pre-specified analysis
Logistic model with player fixed effects (controlling for day of week, standard errors clustered by player); 50 players, 25,003 player-days, overall report rate 68%:

- Coefficient of previous-day load, log(1 + load): **+0.249** (95% CI 0.209 to 0.289). The probability of reporting **rises** with the previous day's logged load.
- The sensitivity model (GLMM, variational approximation) gives the same point estimate: +0.249.

**What "load" is here.** Load is session RPE (RPE × minutes, arbitrary units) that players enter themselves in the same PmSys app as the wellness questionnaire. A day without app use therefore loses both the load entry and the wellness report, and, as shown below, is recorded as zero load. The pre-specified hypothesis was nominally supported, but for this reason the coefficient cannot be interpreted as an effect of training load.

Report rates: 46% when no load was logged on the previous day; 85%, 85%, 86% and 85% across the four quartiles of positive load.

### 3.2 Exploratory analysis (D5, not pre-specified)
The figure `s2_report_rate_by_load.png` suggested that the association came from "zero-load" days rather than from load intensity. Further inspection showed the following (code: `wsa.cli s2-exploratory`).

- **Data structure.** In `daily_load`, every day without a logged session is filled with a load of 0 (10,903 of the 10,909 zero-load days have no session record at all). In this dataset **a rest day cannot be distinguished from a day on which nothing was logged in the app.** The pre-registered principle of keeping "load zero" and "load unknown" apart could therefore not be applied.
- **Restricted to days after a day with logged load:** there is no association between the intensity of logged load and reporting on the next day (coefficient −0.025, 95% CI −0.109 to 0.059; 49 players, 14,018 days). This restriction keeps only days that follow app use, so it says nothing about days without it.
- **By the previous day's combination:**

| Load logged yesterday | Report yesterday | Report rate today | n |
|---|---|---|---|
| Yes | Yes | 88% | 12,444 |
| No | Yes | 81% | 4,514 |
| Yes | No | 62% | 1,627 |
| No | No | 21% | 6,368 |

**Interpretation (exploratory):** These data show no association between the intensity of logged load and reporting. Missing reports are instead serially dependent: a report is much less likely after a day with neither a report nor a logged session. Because both "load logged" and "report made" record use of the same app, this table largely describes app engagement rather than training. It pools all players, conditions on the previous day only and changes two factors at once, so it describes an association, not a mechanism. Runs of empty days may also reflect off-season breaks, the COVID-delayed start of the 2020 season, injury or national-team duty, none of which could be identified in the data used. Whether reports go missing because of the unobserved wellness value itself (missing not at random) cannot be assessed with these data. In practice, runs of empty days may be a useful compliance flag once scheduled breaks are excluded; the finding needs to be confirmed on other data.

---

## 4. S3 — "Who you are" versus "that day"

### 4.1 Between-player share of variance (ICC)

| Item | ICC(1) |
|---|---|
| Mood | 0.42 |
| Stress | 0.39 |
| Readiness | 0.34 |
| Soreness | 0.33 |
| Fatigue | 0.29 |
| Sleep quality | 0.26 |
| Sleep duration | 0.17 |

The values for fatigue (0.285) and readiness (0.340) agree closely with the 0.282 and 0.335 reported by another project on the same dataset (the estimators may differ slightly): a computational reproduction with separate code. As planned, these values are a comparison, not a new finding. No confidence intervals were computed for the ICCs.

### 4.2 Correlations at two levels
In none of the 21 item pairs does the sign change between levels, but the magnitudes differ widely:

| Pair | Between-player r | Within-player r |
|---|---|---|
| Fatigue – soreness | 0.86 | 0.33 |
| Mood – stress | 0.83 | 0.50 |
| Fatigue – mood | 0.79 | 0.24 |
| Sleep quality – soreness | 0.71 | 0.12 |
| Fatigue – readiness | 0.58 | 0.45 |
| Sleep duration – readiness | 0.43 | 0.14 |

**Mixed-effects model:** on days when a player's fatigue score is one point above her own mean, her readiness score is on average **1.028** points higher (within-player association; 95% CI 0.997 to 1.058); the slope across player means is +1.38 (95% CI 0.82 to 1.94). The model has a random intercept only and no autocorrelation term, so these intervals are probably too narrow.

**Uncertainty.** Between-player correlations rest on 49 player means and have wide sampling uncertainty (for r = 0.43, a 95% interval of roughly 0.17 to 0.63); no intervals are reported for the 21 pairs, and no adjustment is made for multiple comparisons. The analysis is descriptive.

**Interpretation:** Such high between-player correlations are consistent with a **response style** (some players score high on every item and others low), although stable differences between players in their actual condition or training could produce the same pattern. Either way, a between-player association cannot be transferred to the individual: sleep quality and soreness correlate at r = 0.71 across player means but only r = 0.12 within a player from day to day. This is a concrete example of the ecological fallacy.

**Note on scale direction:** All within-player correlations between readiness and the other items are positive. This is consistent with every 1–5 item being coded "higher = better". That 5 means "Very fresh" for fatigue and "Excellent sleep" for sleep quality can be seen directly in Figure 2 of the dataset paper. For soreness (5 = "Feeling great"), mood (5 = "Very good mood") and stress (5 = "Very relaxed"), the direction is known only indirectly, from a secondary source: Wiik et al. (2019, Table I), which documents an earlier (2017–2018) deployment of the same app, not SoccerMon itself. Confirmation from the dataset authors would settle these three items. Following the plan, direction is not inferred from these correlations (deviation D3).

---

## 5. S4 — Forecasting readiness

Target: next-day readiness (1–10). Skill = 1 − MAE(model) / MAE(previous value). Values in brackets are 95% CIs from a player-cluster bootstrap. Each rung is evaluated on its own test rows, so differences between rungs mix the effect of the scheme with differences in test-set composition.

| Validation | 7-day mean | Ridge | Gradient boosting |
|---|---|---|---|
| V1 Random rows | 0.078 [0.047, 0.112] | 0.084 [0.036, 0.126] | 0.144 [0.093, 0.188] |
| V2 + leaky preprocessing | 0.078 [0.044, 0.110] | 0.084 [0.037, 0.127] | not run¹ |
| V3 Chronological | 0.041 [−0.006, 0.083] | 0.057 [−0.008, 0.110] | 0.127 [0.060, 0.178] |
| V4 Rolling origin | 0.082 [0.053, 0.109] | 0.081 [0.029, 0.123] | 0.134 [0.087, 0.173] |
| V5 Leave one player out | 0.081 [0.054, 0.107] | 0.081 [0.037, 0.118] | 0.113 [0.056, 0.157] |
| V6 Leave one team out | 0.081 [0.056, 0.107] | 0.073 [0.026, 0.109] | 0.084 [0.021, 0.135] |

¹ V2 tests leakage through scaling and imputation fitted on all rows, which affects ridge. Gradient boosting is unaffected by scaling and handles missing values natively, so it is not run under V2.

Mean absolute error (MAE): 0.78–0.82 points on the 1–10 scale for the previous value, 0.67–0.73 for the best model. Measured against the 7-day mean instead, ridge gains between −0.8% and +1.6% across the six schemes, and gradient boosting 3.5–8.9% under V1–V5 but only 0.3% under V6 (point estimates computed from the MAEs; no paired intervals were computed).

**Why forecast tomorrow's readiness?** For staff, a forecast made the evening before can serve as an expected value against which the next morning's answer is compared. In this project S4 is mainly a lesson in evaluation: how much a model's apparent value depends on the validation scheme and the baseline.

### Hypotheses
The plan did not define numerical decision rules for "exceeds", "small" or "same order", so the verdicts below are interpretive.

- **H1 (a random split is more optimistic): weak support** (no formal test of the difference; the confidence intervals overlap). For gradient boosting, skill is 0.144 under V1 and 0.113–0.134 under V3–V5. The difference is 0.01–0.03 and the confidence intervals overlap substantially. For ridge, V1 and V4–V5 are the same (0.084 / 0.081). In this set-up (features based only on past days, no player identifier), the optimism of a random split is small. The largest drop occurs with transfer to another team (V6: 0.084).
- **H2 (models have little skill over the persistence baseline under V3–V5): partly supported.** As pre-specified against the previous value, skill is 0.057–0.081 for ridge and 0.113–0.134 for gradient boosting, with intervals above zero except ridge under V3. Whether that counts as "small" is a judgement. The previous value is a weak baseline in these data, because with missing days "yesterday" often means several days earlier; against the 7-day mean, which was also pre-specified as a baseline, ridge gains nothing and gradient boosting gains 3.5–8.9%.
- **H3 (the previous value's error is of the same order as the paper's MSE ≈ 0.7): partly supported.** The previous value has an MSE of 1.55–1.75 and the best model 0.90–1.07, roughly 1.3–2.5 times the paper's value. Because the paper's set-up (player selection, split, handling of missing values) is not fully known, this difference is not a judgement on the paper.

### A leak is visible only under the right scheme (exploratory demonstration)
This check is exploratory (it is not part of the plan). When a "player mean" feature that also contains the test-day targets is deliberately added to the model:

| | Computed from training rows only | Including test targets (leaky) |
|---|---|---|
| V1 Random rows | 0.100 | 0.100 |
| V3 Chronological | 0.065 | 0.073 |
| V5 Leave one player out | 0.035 | **0.092** |

The same leak is **not detectable** under a random split, but raises skill by 0.057 (from 0.035 to 0.092) when a player is held out: an evaluation scheme can reveal a leak only if it holds out the information that leaks.

### Null test and its pre-specified positive control (D1)
When the target is permuted across all rows, ridge skill is at most 0.0013 under all six schemes (threshold 0.02). No evidence was found that test labels leak into the features.

D1 also specified a positive control for this test under V1: a leaky player-mean feature should come out ahead of the version computed from training rows only. It did, but only barely (skill 0.0020 versus 0.0003, both far below the 0.02 threshold). The control therefore passes as specified but does not show that the permutation test is sensitive to this kind of leak under V1, which is consistent with the exploratory demonstration above: a random split hides a player-level leak.

---

## 6. S5 — Does response variability change forecast skill? (pre-specified, D7)

S5 was conceived after the S1–S4 results had been seen; it was then specified in deviation D7 before it was run, approved by the project owner as written (D11) and first run at commit `43a10a6`. The outputs were later regenerated at commit `d48b432` with identical numbers (rounded group ranges and an exploratory table added).

**Primary comparison (pre-specified):** skill of gradient boosting over the 7-day mean, low-variability group minus high-variability group: **−0.070** [−0.224, 0.023] under V4 and **−0.070** [−0.240, 0.042] under V5. **The intervals include zero, so the pre-specified comparison is inconclusive.**

**Groups.** The 49 players with at least 30 reports were ranked by their mean normalised entropy over the five 1–5 items and split into tertiles: low variability (17 players, entropy 0.14–0.37), middle (16 players, 0.38–0.50) and high (16 players, 0.51–0.79). The grouping does not use readiness and is not a model input. Test rows of the S4 predictions under V4 (rolling origin) and V5 (leave one player out) were split by group.

| Scheme | Group | Players | Test rows | MAE, previous value | MAE, 7-day mean | Gradient boosting, skill over the 7-day mean |
|---|---|---|---|---|---|---|
| V4 | Low | 17 | 5,209 | 0.625 | 0.586 | 0.019 [−0.125, 0.109] |
| V4 | Middle | 16 | 4,620 | 0.758 | 0.705 | 0.053 [−0.004, 0.095] |
| V4 | High | 16 | 4,440 | 1.040 | 0.933 | 0.090 [0.068, 0.110] |
| V5 | Low | 17 | 6,258 | 0.630 | 0.593 | 0.005 [−0.165, 0.108] |
| V5 | Middle | 16 | 5,717 | 0.789 | 0.726 | 0.019 [−0.084, 0.083] |
| V5 | High | 16 | 4,999 | 1.026 | 0.924 | 0.075 [0.039, 0.105] |

Values in brackets are 95% CIs from a within-group player-cluster bootstrap (1,000 replicates).

### Expectations
- **E1 (the previous value has a smaller error in the low-variability group): consistent with the data; this works as a manipulation check rather than a finding**, since players whose answers vary less are easier to predict by repeating yesterday. MAE 0.625 versus 1.040 (V4) and 0.630 versus 1.026 (V5). No interval was pre-specified for this comparison.
- **E2 (models gain less over the 7-day mean in the low-variability group): direction as expected, not established.** The point estimates are lower in the low-variability group (0.019 versus 0.090 under V4; 0.005 versus 0.075 under V5), but the intervals for the difference include zero under both schemes.

**Descriptive pattern (not a pre-specified test; unadjusted intervals).** In the high-variability group the models' intervals over the 7-day mean lie above zero (V4: ridge 0.050 [0.031, 0.071], gradient boosting 0.090 [0.068, 0.110]); in the low-variability group they include zero (V4: ridge −0.064 [−0.206, 0.009]; V5: −0.049 [−0.157, 0.011]). In the low-variability group the 7-day mean has a very small error, so the skill ratio is unstable for individual players, which widens these intervals.

**What the groups capture (exploratory).** The groups are formed from the five 1–5 items, not from readiness, but they partly track how much readiness itself varies: the Spearman correlation between a player's mean entropy and her within-player readiness SD is 0.53, and the median readiness SD is 0.88, 1.04 and 1.38 in the low, middle and high groups (`tables/s5_exploratory_readiness_sd.csv`). Differences between groups may therefore reflect how variable the target is rather than questionnaire response style.

**Interpretation:** The pattern is compatible with the models adding value mainly for players whose answers vary from day to day, but a difference in significance between groups is not a significant difference: the pre-specified comparison between groups is inconclusive, and in the low-variability group the models were simply not shown to beat the 7-day mean. With about 16 players per group the comparison has low power, as anticipated in D7. Splitting a continuous variable into tertiles also loses information; a continuous player-level moderator would be a better design for a follow-up. Under V4, the entropy used for grouping is computed over all of a player's data, including test months; this is acceptable for comparing methods on the same rows but should be noted. Low response variability may reflect genuinely stable states as well as habitual answering; the data cannot separate the two, so the groups describe variability, not questionnaire quality. With 49 players the tertiles are 17/16/16; the extra player falls into the low group.

---

## 7. Limitations

- **Scale direction:** The direction of readiness, fatigue and sleep quality is known from Figure 2 of the dataset paper. For soreness, mood and stress it is known only from a secondary source, Wiik et al. (2019, Table I), which documents an earlier deployment of the same app. On stress, a higher score means less stress. The findings are written so that they do not depend on direction.
- **Rest days cannot be told apart from days with nothing logged** (Section 3.2). The pre-specified S2 result should therefore be read as an association with "a logged day" rather than with "load".
- **Match-day information was not used** (it is in an out-of-scope folder). The day-of-week control captures part of this cycle; the weekly match cycle may also be one reason why a 7-day mean is hard to beat.
- **Season calendar:** off-season breaks, the COVID-delayed 2020 season, injury periods and national-team duty could not be identified in the data used, so they may account for part of the missingness and of the within-player variation.
- **Sample:** two teams, 49–50 players, two seasons. The findings cannot be generalised directly to other clubs or to men's football.
- **Exploratory findings** (Section 3.2 and the leak demonstration in Section 5) are not pre-specified and need confirmation.
- **Pre-specification:** the plan is dated by the author and was not filed with an external registry; dates before 14 December 2026 cannot be verified from the public history. Before writing the plan, the author had read the dataset paper (including its correlation matrix and its statement on missing data) and the ICC values of `varunrout/player-availability-analysis`, as the plan itself records in Section 1.
- **A future, unseen player** (time and player held out together) was not tested.

---

## 8. What this means for a club performance analyst

1. **Judge items one by one.** Stress (31% of players) and, to a lesser extent, mood (12%) are almost constant for some players, so they add little to routine day-to-day variation; a sudden change from a stable baseline may still be worth a conversation. Fatigue, sleep quality and soreness carry more day-to-day variation. Remember that stress is scored 5 = "Very relaxed".
2. **Do not apply between-player associations to individuals.** Strong associations across players may reflect response style or stable differences between players. Individual monitoring should look at deviations from the player's own rolling baseline (for example the previous 28 days), not from a whole-season mean, which would use future data.
3. **Treat missing reports as a compliance question first.** In these data missing reports cluster in runs of non-use rather than after heavy days (exploratory). Once scheduled breaks are excluded, a run of empty days in season is a reason to check in with the player.
4. **Separate "rest" from "not logged" at the point of data collection.** Record rest and off days from the club calendar, not from the app; otherwise load data are silently misread.
5. **Ask any forecasting product whether it beats a 7-day mean.** In these data the 7-day mean performs as well as a linear model, and gradient boosting improves on it only modestly (3.5–8.9% within a team, 0.3% across teams).

---

## 9. Output files (`results/real/`)

| File | Content |
|---|---|
| `gonogo.md`, `gonogo.json` | Day-1 check |
| `summary.json` | S1–S3 summary statistics |
| `tables/s2_*.csv/json` | Report rates and exploratory S2 tables |
| `tables/s3_icc.csv`, `tables/s3_two_level_correlations.csv` | ICC and two-level correlations |
| `tables/s4_ladder_metrics.csv`, `tables/s4_shuffled_target_check.csv` | Leakage ladder and null test |
| `tables/s5_groups.csv`, `tables/s5_by_group.csv`, `tables/s5_contrast.csv` | S5 groups (sizes and entropy ranges, rounded), metrics by group and the primary contrast |
| `tables/s5_exploratory_readiness_sd.csv` | Exploratory: readiness variability by S5 group |
| `figures/*.png` | Seven figures |
| `run_log.jsonl` | Append-only log of every run |

No output contains a player identifier; every analysis command ends with an automatic scan of its output folder.

---

## References

- Midoglu, C. et al. (2024). *Scientific Data*, 11, 553. https://doi.org/10.1038/s41597-024-03386-x
- SoccerMon, Zenodo 10033832 (CC BY 4.0). https://doi.org/10.5281/zenodo.10033832
- Saw, A. E., Main, L. C. and Gastin, P. B. (2015). Monitoring athletes through self-report: factors influencing implementation. *Journal of Sports Science & Medicine*, 14(1), 137–146. https://pmc.ncbi.nlm.nih.gov/articles/PMC4306765
- Meade, A. W. and Craig, S. B. (2012). Identifying careless responses in survey data. *Psychological Methods*, 17(3), 437–455. https://doi.org/10.1037/a0028085
- Curran, P. G. (2016). Methods for the detection of carelessly invalid responses in survey data. *Journal of Experimental Social Psychology*, 66, 4–19. https://doi.org/10.1016/j.jesp.2015.07.006
- Duignan, C. et al. (2020). *Journal of Athletic Training*, 55(9), 944–953. https://pmc.ncbi.nlm.nih.gov/articles/PMC7534939
- Wiik, T. et al. (2019). Predicting peek [sic] readiness-to-train of soccer players using long short-term memory recurrent neural networks. *International Conference on Content-Based Multimedia Indexing (CBMI)*. https://doi.org/10.1109/CBMI.2019.8877406
- Jarmann, A. L. (2023). *Identifying Injury Risk Factors for Elite Soccer Teams Using Survival Analysis* (MSc thesis, University of Oslo). https://hdl.handle.net/10852/103907
- Liu, Y. and Li, H. (2026). *PLOS ONE*, 21(11), e0362663. https://doi.org/10.1371/journal.pone.0362663
- Kulakou et al. (2022). *Engineering Proceedings*, 18(1), 37. https://www.mdpi.com/2673-4591/18/1/37
- Aikeremu, A. et al. (2026). Limited prediction of self-rated performance in elite female footballers. *International Journal of Clinical and Health Psychology*, 26, 100727. https://doi.org/10.1016/j.ijchp.2026.100727
- `Clement0242/athlete-data-governance` (zero-load coding). https://github.com/Clement0242/athlete-data-governance
- `varunrout/player-availability-analysis` (ICC comparison). https://github.com/varunrout/player-availability-analysis

---

## Addendum (11 and 14 December 2026): attribution after the literature review

- **Priority of the zero-load finding.** The finding in Section 3.2, that days without a session are recorded with a load of 0 so that rest cannot be distinguished from unlogged training, was documented before this project by Liu and Li (2026, *PLOS ONE* e0362663) and in the `Clement0242/athlete-data-governance` repository. This project's contribution is to account for the problem and show that missingness is associated with lapses in use rather than with load intensity.
- **Scale direction.** Liu and Li (2026) report, citing the PmSys screenshot in the dataset paper, that a higher fatigue score means "fresher" and, citing Jarmann (2023), that a soreness score of 5 means "feeling great". Figure 2 (examined directly on 14 December 2026) confirms the direction for readiness, fatigue and sleep quality. Wiik et al. (2019, Table I), reproduced by Jarmann (2023, Table 2.1), give the anchors of all five 1–5 items. This agrees with the observation in Section 4.2 that every item correlates positively with readiness.
- **Context for H3.** A readiness-forecasting study by the same group on the same data (Kulakou et al. 2022) reports a best MSE of ≈ 1.19. This differs from the ≈ 0.7 in the dataset paper and is closer to the 0.90–1.07 of the best model here. Because the set-ups differ, this is context only.
- **An additional study (14 December 2026).** Aikeremu et al. (2026), found during citation screening, observed restricted dispersion in the mood and stress items. This agrees in direction with Section 2 (stress and mood are the least variable items). Because that study used a different target and sample (pre-match records), the figures are not compared numerically.
- Full comparison: [`literature_review.md`](literature_review.md).
