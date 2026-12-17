# Analysis plan (pre-registration)

> **Note on language.** This plan was written in Turkish and frozen on 11 December 2026, before the data were downloaded. This file is an English translation, made on 14 December 2026 when the repository was converted to English (see deviation D10). The original Turkish wording is preserved in this repository's history: the final Turkish text (D1–D9) is in commit `41de819`; D1–D7 first appear in `fca78d5`, D8 in `f7f9d7c` and D9 in `41de819`. Where the translation and the original differ, the original governs.

**Project:** What does "I'm tired" measure? Measurement quality of SoccerMon wellness self-reports and leakage in the evaluation of predictions
**Version:** 1.0 (written before the data were seen)
**Date:** 11 December 2026
**Status:** Data not yet downloaded. This plan was frozen before any result from the real data was seen. Every later change is appended, with its date and rationale, to the "Deviations" section below; earlier text is never deleted.

---

## 1. Aim and novelty

SoccerMon (Midoglu et al. 2024, *Scientific Data*) publishes subjective and GPS data collected from two elite Norwegian women's football teams in the 2020 and 2021 seasons under CC BY 4.0. This project uses **only the subjective archive**.

The previous studies with this dataset that we found mostly perform **injury prediction** or **readiness prediction**:

- The dataset paper itself: univariate LSTM readiness forecasting, 80% training / 20% test, MSE ≈ 0.7. The paper does not state clearly whether the split was chronological.
- `varunrout/player-availability-analysis` (GitHub): a careful leakage audit for injury onset, within-player/between-player variance shares (between players: fatigue 28.2%, readiness 33.5%), unseen-player tests.
- `zacfrappier/SoccerMon-Injury-Prediction` (GitHub): injury prediction, missing-data and imputation checks.
- On arXiv: SoccerGuard, DeepHit-based injury studies and imputation comparisons.

**What sets this project apart:** auditing the wellness questionnaire as a *measurement instrument* rather than as a *prediction input*. The question is not "Which model is better?" but "What do these numbers measure, how well, and how much does the evaluation method change the result when this measurement is predicted?" Injury and illness data are **never used** (Section 7).

## 2. Data

- **Source:** Zenodo record 10033832, file `subjective.zip` (705.8 kB), MD5 `a3e86aeca611f77c9331a535eae00bf7`. Licence: CC BY 4.0.
- **Files used:**
  - `wellness/{fatigue, mood, readiness, sleep_duration, sleep_quality, soreness, stress}.csv`: wide date × player tables.
  - `training-load/daily_load.csv`: wide date × player table.
  - `training-load/session.json`: session lists keyed by player (`date, duration, rpe, srpe`). Used only for session counts and load.
- **Files deliberately not used:** `injury/`, `illness/`, `game-performance/` and all GPS (objective) archives. The code does not read these folders; any attempt to read them is blocked by a test.
- **Expected format** (inferred from two independent open-source repositories, to be verified on day 1): first column a date (`dd.mm.yyyy`), other columns player identifiers prefixed `TeamA-…`/`TeamB-…`, empty cell = no response.

## 3. Day-1 Go/No-Go gate (`scripts/day1_gonogo.py`)

Each item is reported as PASS / FAIL / UNCLEAR. The output contains no player identifier.

1. **Integrity:** Does the MD5 of the downloaded file match the value above?
2. **Licence:** If the archive contains a separate README/LICENSE, does it conflict with CC BY 4.0?
3. **Schema:** Are the expected files present, can the date column be parsed, are the player columns prefixed `TeamA-`/`TeamB-`, and do all wellness files share the same player set and date index?
4. **Value ranges:** Are the observed values of each item on the documented scale (fatigue, mood, sleep quality, soreness 1–5; readiness 1–10; stress 1–5 or 1–10, as the paper is inconsistent; sleep duration in hours)? Are there fractional values?
5. **Counts:** Are the number of players (paper: 50) and of wellness reports (paper: 17,002) consistent?
6. **Scale direction:** Is it documented, for each item, whether a high value is "good" or "bad"? If not, the item is marked **UNCLEAR** and its direction is *not inferred* from the data itself (that inference would be circular). Interpretations that require direction are reported with the direction marked as unclear.

**Criterion:** analysis starts if checks 1, 3 and 5 pass. If check 6 remains unclear, analysis continues but no sentence that depends on direction is written.

## 4. Research questions and analyses

### S1. Measurement quality: how much "information" do these answers carry?

For each player × item (descriptive only, no inferential tests):

| Metric | Definition |
|---|---|
| Coverage | Share of days answered within the player's active period (first to last response) |
| Modal share | Share of answers equal to the player's most frequent value |
| Scale used | Number of distinct values used / number of values on the scale |
| Within-player SD | The player's standard deviation on that item |
| "Straight-lined" day | All 1–5 items take the same value on the same day |
| Copied day | All items identical to the previous day |
| Longest run | Longest run of the same value (days) |
| Uninformative player | Share of players with a within-player SD < 0.25 (almost always the same answer) |

The threshold (0.25) is fixed in advance; 0.10 and 0.50 are also reported as a sensitivity analysis.

### S2. Is missingness random?

For every day within a player's active period, the variable "is there a wellness response?" (0/1) is modelled:

- **Model:** logistic regression, response ~ previous-day load (log1p) + day of week + team + player fixed effect. Standard errors are clustered by player.
- **Pre-specified hypothesis:** previous-day load is associated with the probability of responding (direction not specified in advance). If there is no association, the report states "no load-related missingness found within this scope".
- **Caution:** "no session logged" does not mean rest; load zero and load unknown are kept apart.

### S3. Within-player and between-player associations

- For each item, the between-player share of variance (ICC(1), one-way random-effects model). For fatigue and readiness, the values are reported as a **comparison** with those of the earlier project (28.2%, 33.5%), not as a new finding.
- Correlations between item pairs at two levels: (a) between player means (between players), (b) between deviations from the player mean (within players). A difference in sign or magnitude between the two levels is reported as an example of the "ecological fallacy".
- Mixed-effects model: readiness ~ fatigue_deviation + fatigue_player_mean + (1 | player). The same structure for the other items as a secondary analysis.

### S4. Leakage ladder: how hard is it to predict readiness?

- **Target:** readiness(t), 1–10.
- **Inputs:** readiness(t−1 … t−7), the other six items at t−1, load(t−1). Indicator variables for missing lags; imputation is learned only from the training set.
- **Baselines (first):** B0 overall training mean; B1 the player's training mean; B2 last observed value (persistence); B3 mean of the last 7 days.
- **Models:** M1 ridge regression (pooled); M2 histogram-based gradient boosting. Hyperparameters are chosen only by inner validation within the training set.
- **Validation schemes (the ladder):**

| Rung | Scheme | Expected leakage |
|---|---|---|
| V1 | Random 80/20 split at row level | Highest (neighbouring days in training and test) |
| V2 | V1 + scaling and imputation learned from all data | V1 + preprocessing leakage |
| V3 | Single chronological cut (80/20) with a 7-day gap | No temporal leakage |
| V4 | Rolling-origin forward chaining (monthly folds), 7-day gap | No temporal leakage, more stable estimate |
| V5 | Leave one player out | Generalisation across players |
| V6 | Leave one team out (A→B, B→A) | Transfer across teams |

- **Metrics:** MAE (primary), RMSE, MSE (for comparison with the paper), and **skill over persistence** = 1 − MAE(model) / MAE(B2). Uncertainty: player-cluster bootstrap (1,000 replicates), 95% interval.
- **Pre-specified hypotheses:**
  - H1: skill under V1 exceeds skill under V3–V5 (leakage).
  - H2: under V3–V5, the models' skill over the persistence baseline is small (the interval may include zero).
  - H3: the MSE of the persistence baseline is of the same order of magnitude as the ≈ 0.7 reported in the paper. (Because the paper's split is unclear, this is presented only as context, not as a judgement on the paper.)
- **Sanity check:** in each scheme, skill should be close to zero when the target is shuffled within players; if it is not, the pipeline leaks and the analysis stops.

## 5. Exclusion rules

- S1 and S3: players with at least 30 wellness responses. Sensitivity: no exclusion.
- S4: rows without a readiness response on the target day are excluded (the target is unknown). Missing inputs are not a reason for exclusion.
- No player is excluded on the basis of the results.

## 6. Reporting

- The primary results are the tables in Section 4. Additional analyses are labelled "exploratory".
- Every number is recorded together with the command that produced it and the MD5 of the data (`results/run_log.jsonl`).
- "Hypothesis not supported" and "no difference found" are valid results and will be reported.

## 7. Ethics and privacy (not legal advice)

- The data were anonymised and published with the players' written consent to open publication and with the approval of the Norwegian data protection authority. Because the project works with two small teams, it nonetheless takes the risk of re-identification seriously.
- **Injury, illness and match-performance data are not read.** Because wellness items (mood, stress, sleep) may count as health-related, they are reported only in aggregate.
- **No published output contains a player identifier, a dated series per player or an individual row.** Player-level distributions are shown only unlabelled and sorted. This rule is enforced by an automated test.
- Raw and derived data are not placed in the repository; a download script and attribution are provided.
- No analysis attempts to infer who a player or a team is.

## 8. Deviations

### D1 — The design of the sanity check changed (11 December 2026, before the real data were seen)

- **Planned:** the target is shuffled within players; skill should be close to zero.
- **Problem:** on synthetic data this test gave ridge a skill of about 10% over the 7-day mean (B3) even under schemes where leakage is impossible (V5 leave one player out, V6 leave one team out). Root cause: a target shuffled within players still carries the player's average level, and that level can legitimately be learned from the real lags and the other items. Ridge estimates this level better than the 7-day mean. The test was measuring legitimate learning rather than leakage, so it was not a valid null test.
- **New design:** the target is shuffled **across all rows** and ridge is compared with the overall training mean (B0). No legitimate link then remains between inputs and target; a skill ≥ 0.02 counts as a leak. To show the power of the test, a **positive control** was added under V1: a player-mean feature that contains the test labels (a deliberate leak) is compared with a version computed from training rows only; the leaky arm should come out ahead.
- **Limitation:** global shuffling catches leaks in which test labels enter the features; it does not catch the "temporal" optimism that comes from autocorrelation between neighbouring days. That optimism is already measured by the ladder itself (the difference between V1 and V3–V5).
- **This change was made on synthetic data, before any result from the real data was seen.**

### D2 — Note for the record: scale direction partly documented (11 December 2026, before the real data were seen)

- The plan did not change; a new source was found for Go/No-Go check 6.
- SoccerMon was collected with the PmSys app. The paper on PMData, a sister dataset from the same app (Thambawita et al. 2020, ACM MMSys'20, Section 3.2), documents the direction of **readiness**: 0 "not ready at all", 10 "could not feel better, ready for anything". The SoccerMon paper gives the same item as 1–10; whether the lower bound is 0 or 1 will be checked against the observed range in Go/No-Go check 4.
- For the 1–5 items (fatigue, mood, sleep quality, soreness, stress) the same paper says only "3 normal, 1–2 below normal, 4–5 above normal"; the direction **remains unclear**. No statement of the form "high = good" is made for these items; the authors may be asked.

### D3 — Additions after external review (11 December 2026, before the real data were seen)

The project description was reviewed from four separate reviewer perspectives. Points accepted, rejected and already implemented:

**Accepted and implemented**
1. **Scope of the S1 threshold:** the within-player SD < 0.25 threshold (and the sensitivity thresholds) applies only to the 1–5 items. Readiness (1–10), sleep duration (hours) and stress, whose scale is unclear, are not assessed with this threshold. (The code applied the threshold to every item; this was corrected.) A player who answers "3" on 94 days and "4" on 6 days has an SD of 0.239, so the threshold on its own is fragile.
2. **Additional S1 metrics:** scale-independent **normalised Shannon entropy** (0 = always the same answer, 1 = all values on the scale equally frequent) was added. **0.35** was added to the sensitivity thresholds (0.10 / 0.25 / 0.35 / 0.50).
3. **S2 sensitivity model:** the main model **remains a logistic regression with player fixed effects** (pre-registered; the question asked concerns the within-player association, fixed effects remove between-player confounding entirely, and with hundreds of days per player the incidental-parameters bias is negligible). In addition, a **random-intercept logistic model (GLMM)** including the player's mean load as a separate term (Mundlak) is reported as a sensitivity analysis. This model also keeps players who report every day in the sample. On synthetic data both models recover the same effect (−0.353 and −0.352; planted −0.35).
4. **Clarification of V4:** the training window in V4 is **expanding**: for each monthly test fold, all data up to 7 days before that month are used for training.

**Already implemented**
- A **day-of-week** fixed effect has been in the S2 model from the start (to separate the effect of days off).
- The distinction between "no load logged" and "load zero" has been in place from the start.
- Player-level figures are unlabelled, sorted and carry no date or team labels; extreme values are not highlighted.

**Added as limitations (scope unchanged)**
- **Match-day (MD) cycle:** match-day information is in the match-performance folder, which is out of scope. The day-of-week fixed effect captures part of this cycle; the rest is reported as a limitation.
- **"Future unseen player" (time and player held out together):** not added to V1–V6; to be noted in the discussion.

**Rejected**
- **Inferring the direction of the 1–5 items from the data** (e.g. from the sign of their correlation with readiness): this contradicts the principle in Go/No-Go check 6. If direction were inferred this way, every interpretation of the sign of the inter-item correlations in S3 would become circular. Direction is learned only from documentation or from the authors. These correlations may be reported descriptively but are not used to infer direction.

### D4 — Stress scale determined by the Go/No-Go result (11 December 2026, after Go/No-Go, before the analyses)

- Go/No-Go check 4: in the real data, stress values lie within 1–5 (n = 16,997, no out-of-scale or fractional values). The 1–10 range given in the paper is not observed in the data.
- Stress was therefore moved to the 1–5 items: the SD thresholds, entropy and "straight-lined" / "copied day" checks in S1 are now computed over five items (fatigue, mood, sleep quality, soreness, stress). Section 4, S1 of the plan already referred to "all 1–5 items"; this change does not narrow the plan but resolves an ambiguity.
- Go/No-Go result: checks 1 (MD5), 3 (schema) and 5 (50 players; 17,008 report days, paper 17,002) passed → **GO**. Scale direction (check 6) unclear except for readiness.
- No result of S1–S4 had been seen when this change was made.

### D5 — Exploratory analysis after S2 (11 December 2026, AFTER the S1–S4 results were seen)

Everything in this section is **exploratory, not pre-registered**, and was done after the results were seen.

- **Why:** the pre-registered S2 model showed that the probability of reporting rose with previous-day load (coefficient +0.25). The report-rate figure suggested that this association came from "zero-load" days rather than from load intensity. The share of zero-load days (43.6%) looked high for rest days in elite football.
- **Finding 1 (data structure):** in the `daily_load` file, load is filled with 0 on every day without a session record: 10,903 of the 10,909 zero-load days have no session record at all, and every day with positive load has one. In this dataset **"rest" cannot be distinguished from "nothing was logged in the app that day".** The plan's principle of keeping "load zero" and "load unknown" apart could not be applied to these data; the `load_prev_known` variable cannot make this distinction. This limits the interpretation of the pre-registered S2 model.
- **Finding 2:** on days following a training day only, no association was found between load intensity and reporting (coefficient −0.025, 95% CI −0.109 to 0.059; 49 players, 14,018 days).
- **Finding 3:** splitting today's report rate by whether a report was made the previous day: report yesterday and load logged 88%; report yesterday, no load logged 81%; no report yesterday, load logged 62%; no report yesterday, no load logged 21%. Missingness appears to be largely explained by **persistent lapses in app use**.
- **Additional figure and tables:** `s2_exploratory_engagement.png/.csv`, `s2_exploratory.json`, `s2_exploratory_zero_load.json`. The label "0 (rest)" in the S2 figure was corrected to "0 (no record)".

### D6 — Note for the record: scale direction and previous studies (11 December 2026, after the results)

- The plan did not change. The literature review found Liu and Li (2026, *PLOS ONE* e0362663). Citing the PmSys screenshot in the dataset paper, this study reports that **a high fatigue score = fresher**, and citing Jarmann's (2023) thesis, that **soreness 1 = "very sore", 5 = "feeling great"**. For these two items the direction is now considered documented by secondary sources (not verified directly). Direction remains unclear for mood, sleep quality and stress.
- The same study documented, before this project, that zero load means "no session" (Finding 1 in D5); an attribution note was added to the results document accordingly.

### D7 — Pre-registration of S5: does questionnaire quality affect forecasting skill? (14 December 2026, before S5 was run on the real data)

**Status:** written, and the code tested on synthetic data. **Not yet run on the real data**; it will be run after the project owner's approval. If this text is changed after approval, the change is added as a separate deviation.

**Rationale:** S1 showed that players differ greatly in how much their answers vary; S4 showed that the models beat simple baselines only by a small margin in readiness forecasting. For players who always give similar scores, the "previous value" is already close to the observed value, so the error looks small, but that does not show that a model has learned anything. The pooled S4 results may mix these two effects.

**Grouping:**
- Among the players who meet the S1 coverage rule (at least 30 reports), players are ranked by the **mean of their normalised entropies** across the five 1–5 items (fatigue, mood, sleep quality, soreness, stress) and split into three equal-sized groups: low, middle and high variability. Ties are broken by the alphabetical order of the player code.
- The grouping does not use the target (readiness); it is not a model input and is used only to split the results.

**Analysis:**
- The S4 predictions (same models, same folds) are reproduced; test rows under the **V4 (rolling origin)** and **V5 (leave one player out)** schemes are split by group.
- For each group × scheme: number of players and rows; MAE of the previous value (B2), the 7-day mean (B3), ridge (M1) and gradient boosting (M2); skill of M1 and M2 over B2 and B3; 95% confidence interval from a within-group player-cluster bootstrap (1,000 replicates).
- **Primary comparison:** M2's skill over B3 between the low- and high-variability groups; a 95% interval for the difference from the within-group bootstrap differences.

**Pre-specified expectations:**
- E1: the MAE of B2 (previous value) is smaller in the low-variability group than in the high-variability group.
- E2: M2's skill over B3 is smaller in the low-variability group than in the high-variability group.
- If the expectations do not hold, if the interval includes zero or if the result goes in the opposite direction, this is reported as observed.

**Limitation:** with about 16 players per group, the confidence intervals will be wide; the results are a pre-registered but low-powered comparison, not an exploratory analysis.

### D8 — Note for the record: verification of scale direction against the primary source (14 December 2026, after the results)

- Plan, code and results unchanged. Figure 2 (PmSys screenshots) and Table 1 on the publisher's page of the dataset paper were examined directly.
- **Direction documented from the primary source:** readiness (1 = "Not ready at all" … 10 = "Can't wait!"), fatigue (1 = "Very tired" … 5 = "Very fresh"), sleep quality (1 = "Insomnia" … 5 = "Excellent sleep"). Fatigue, previously documented only by a secondary source (D6), is now documented by the primary source.
- **Still undocumented:** the figure contains no screen for mood or stress; for soreness there is only a secondary report (via Jarmann 2023 and Liu and Li 2026). No sentence that depends on direction is written for these three items (the principle of Go/No-Go check 6 applies).
- **Stress scale:** Table 1 gives stress as 1–10, while the main text gives the remaining items as 1–5; this inconsistency should be read together with the observation in D4 (1–5 in the data).
- This note is for documentation only; it does not change any analysis decision.

### D9 — Note for the record: scale direction completed from a secondary source (14 December 2026, after the results)

- Plan, code and results unchanged. The full text of Jarmann's (2023) thesis was examined. Table 2.1 (after Wiik et al. 2019) gives the scale anchors of the five 1–5 items: fatigue 1 = "Very tired", 5 = "Very fresh"; soreness 1 = "Very sore", 5 = "Feeling great"; sleep quality 1 = "Insomnia", 5 = "Very restful"; mood 1 = "Very bad mood", 5 = "Very good mood"; stress 1 = "Highly stressed", 5 = "Very relaxed".
- This narrows the "still undocumented" list in D8: the direction of mood, soreness and stress is now known from a secondary source (the primary source has no screen for these three items). **On the stress item, a high score means less stress.**
- In interpretations that depend on direction, the secondary source should be cited for these items. That all 1–5 items correlate positively with readiness is consistent with these directions; in line with the plan, direction was not inferred from these correlations.
- This note is for documentation only; it does not change any analysis decision.

### D10 — Note for the record: translation of the repository and the original source of the scale anchors (14 December 2026, after the results)

- Plan, analysis logic and numerical results unchanged; only output labels and messages in the code were translated.
- **Translation.** The repository was converted from Turkish to English. This file is a translation of the plan and of deviations D1–D9; the final Turkish text is in commit `41de819` (D1–D7 first appear in `fca78d5`, D8 in `f7f9d7c`) and governs in case of any discrepancy. Figure titles, table labels and the Go/No-Go report are generated in English from this point on. Outputs in `results/real/` produced before the translation keep their Turkish labels until they are regenerated, and earlier entries in the append-only run log keep theirs permanently.
- **Original source of the scale anchors.** Wiik et al. (2019, CBMI, Table I) was examined. It gives the same anchors for the five 1–5 items as Jarmann (2023, Table 2.1), so the latter reproduces the former. Wiik et al. describe the same PmSys app on earlier data (two Norwegian teams, 2017 and 2018), not SoccerMon. The wording of one anchor differs between the app screen in the dataset paper and this table (sleep quality 5: "Excellent sleep" on screen, "Very restful" in the table); the direction is the same.
- This note is for documentation only; it does not change any analysis decision.

### D11 — Note for the record: the reviews in D3, and approval of S5 (14 December 2026, before S5 was run on the real data)

- **Clarification of D3.** The "four separate reviewer perspectives" in D3 were four structured reviews of the project description, each from one perspective: (1) methodology, (2) sport science, (3) software engineering and reproducibility, and (4) ethics and communication. Each recommendation was checked against the code and the plan, and the decisions were recorded in D3 before the real data were seen. The reviews are summarised in the project description of 11 December 2026, which is not part of this repository. D3 itself is unchanged.
- **Approval of S5.** The project owner approved D7 as written on 14 December 2026 at 23:07 (UTC+3), before S5 was run on the real data. S5 is run exactly as specified in D7 (V4 and V5, entropy tertiles, 1,000 bootstrap replicates); no part of D7 was changed after approval.
- This note does not change any analysis decision.

### D12 — Note for the record: terminology, provenance, stale pointers and the D1 positive control (14 December 2026, after S5 was run)

- Plan, analysis logic and numerical results unchanged. This note responds to an internal audit of the repository.
- **"Pre-registration."** The plan was not filed with an external registry. Throughout this repository it is described as *pre-specified*: written and dated by the author before the analyses were run, with later changes appended as dated deviations. The dates before 14 December 2026 (when the public history of this repository begins) are the author's own record. Before writing the plan, the author had read the dataset paper, including its correlation matrix and its statement on missing data, and the ICC values of `varunrout/player-availability-analysis`; Section 1 records this. The term "pre-registration" in the title and body above is kept as translated.
- **D3.** "External review" in D3 refers to the four structured reviews described in D11; they were not a formal peer review.
- **Stale pointers in the frozen text.** Section 3 names `scripts/day1_gonogo.py`; the check is run with `python -m wsa.cli gonogo`. Section 6 names `results/run_log.jsonl`; each output folder has its own log, e.g. `results/real/run_log.jsonl`. The status line at the top ("Data not yet downloaded") describes the plan at the time it was frozen.
- **D1 positive control.** Under V1, the leaky player-mean arm came out ahead of the training-only arm as specified, but only barely (skill 0.0020 versus 0.0003, both far below the 0.02 threshold). The control passes as written but does not demonstrate that the 0.02 rule is sensitive to this kind of leak. This is reported in `docs/results.md`, Section 5.
- **D5 code.** The exploratory analyses of D5 that were not produced by `wsa.cli run` (the zero-load cross-tabulation and the two auxiliary models) are now reproduced exactly by `python -m wsa.cli s2-exploratory`.
- **S5.** S5 was conceived after the S1–S4 results had been seen and specified in D7 before it was run. An exploratory check, added after S5 was run and not part of D7, shows that the entropy groups partly track the variability of readiness itself (`tables/s5_exploratory_readiness_sd.csv`).
- This note does not change any analysis decision.

### D13 — Corrections and supplementary analyses after an internal evaluation (17 December 2026, after all results)

This note responds to an internal evaluation of the repository on 17 December 2026: a consistency and reproduction review, a sport-science review and a statistical-methods review, each by a separate AI agent; every finding was checked against the code and tables by the coordinating AI agent, and the owner and her mentor reviewed the resulting report. The plan text above is unchanged. Everything marked *supplementary* below was added after the results were seen and is exploratory.

- **Code error in S1 (corrected).** The "longest run of the same value (days)" index skipped missing days, so a run could bridge gaps of any length. It now counts consecutive calendar days and ends at a missing day. Median values for the 49 eligible players change as follows (old → new): fatigue 19 → 13, mood 37 → 24, readiness 9 → 7, sleep quality 19 → 11, soreness 18 → 12, stress 50 → 20. No other S1 index used this function. All other outputs were regenerated and are unchanged, apart from the approximate (variational) GLMM sensitivity estimate in S2, which differs at about 1e−10.
- **Pre-specified items that had not been reported (now reported).** Two items were reported for the first time. First, the "no exclusion" sensitivity analysis in Section 5. With all 50 players, the share of players with near-constant answers is 30% instead of 31% for stress and 14% instead of 12% for mood, and the ICCs change by at most 0.001. Second, the secondary mixed models "for the other items" in S3. Both are in `tables/d13_no_exclusion_sensitivity.csv` and `tables/d13_s3_mixed_models.csv`.
- **Wording correction for S4.** The gradient-boosting hyperparameters were fixed in advance, with only early stopping on an inner split of the training rows. They were not tuned by inner validation as Section 4 states. Ridge chose its penalty by inner cross-validation (RidgeCV). No tuning used test folds.
- **Test change (AGENTS.md rule 11).** With the owner's explicit approval, `test_real_run_requires_approval` now reaches the `--approved` gate. Before, it stopped at the MD5 check and would have passed without the gate.
- **Supplementary analyses (exploratory),** produced by `python -m wsa.cli supplement`:
  - paired player-cluster bootstrap intervals for model skill over the 7-day mean;
  - a same-row comparison of V1 with V3, V4 and V5 for H1, because the rungs had been compared on different test rows;
  - integer-forecast sensitivity with exact and ±1 hit rates, because MAE on an integer target penalises continuous forecasts;
  - leave-one-player-out influence for the S5 groups;
  - random-slope mixed models;
  - player-cluster bootstrap intervals for the ICCs.

  The same-row comparison changes the reading of H1 from "weak support" to "supported for V4 and V5, small in absolute size; inconclusive for V3". This regrading is post hoc, rests on the single random split evaluated under V1, and is labelled as such in `docs/results.md`, where the pre-specified verdict is kept next to it.
- **Instrument and sources.** The five 1–5 items closely resemble the McLean et al. (2010) wellness questionnaire: the same five constructs, scored from 1 (worst) to 5 (best), with different anchor wording in the app. The description of 3 as "normal" comes from the SoccerMon dataset paper ("3 normal, 1–2 below normal, 4–5 above normal"; see D2), not from McLean et al., whose questionnaire labels 3 as "normal" only for fatigue, soreness and stress. The direction evidence recorded in D2, D6 and D8–D10 is consistent with this resemblance. The documentation now notes the resemblance and adds missing sport-science references (Saw et al. 2015b, 2016; Jeffries et al. 2020; Thorpe et al. 2016; McQuilliam et al. 2025; Hooper and Mackinnon 1995).
- **Pre-publication check.** The check now also requires every number in the README's key findings to appear in `docs/results.md`. The README had stated point estimates without the caveats given in `docs/results.md`, and the check covered only tables in `docs/results.md`.
- This note does not change any pre-specified analysis decision.
- *Follow-up, 17 December 2026 (after publication of this note):* wording of the leak demonstration aligned in two remaining places. The pre-publication check now matches README numbers as whole, signed numbers. A failure of the pre-specified random-intercept fit in the supplementary mixed models is now raised instead of being recorded as missing. No analysis decision and no reported number changed.

### D14 — Note for the record: the S2 GLMM sensitivity fit is now seeded (17 December 2026, after all results)

- **What was wrong.** `fit_glmm` is the variational-Bayes random-intercept model added in D3 as the sensitivity analysis for S2. It took a `seed` argument but never used it, and the command line did not pass one. The statsmodels optimiser therefore drew its starting values from fresh operating-system entropy on every run. Repeated runs gave estimates that differed at about 1e−10. In about one run in six on the synthetic test data, the fit ended with a "VB fitting did not converge" or an overflow warning. Both were found while investigating an intermittent test warning.
- **Change.** The fit now uses the project seed (`config.SEED`, 20261211), the same seed the run log records. Under statsmodels 0.15 and later the seed is passed as `rng`. Under statsmodels 0.14, which has no `rng` argument, numpy's global random state is seeded for the duration of the call and then restored. The model, its terms and its role as a sensitivity analysis are unchanged; the seed only sets the optimiser's starting values. Tests: `tests/test_glmm_seed.py`.
- **Effect on reported results.**
  - The S1–S4 analysis was re-run twice on the real data on 17 December 2026, at commit `e58bc4a`, with seed 20261211 and a verified archive MD5. The output went to `results/repro`, which is not committed.
  - The two runs gave identical GLMM values.
  - The seeded estimate differs from the committed unseeded one by 5.5e−10. It is +0.249 to the reported precision, as in `docs/results.md`.
  - Neither run produced a convergence warning.
  - The primary fixed-effects coefficient is unchanged.
  - The committed results in `results/real` were not regenerated.
- **Scope of "identical".** Runs are identical only within the same software environment. Across statsmodels or scipy versions the start values or the optimiser differ slightly. On the synthetic test data, statsmodels 0.14.4 and 0.15.0 agree to about 1.6e−10 with the same seed.
- This note does not change any pre-specified analysis decision.
