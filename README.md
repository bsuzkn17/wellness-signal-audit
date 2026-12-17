# wellness-signal-audit

**What does "I'm tired" measure?** An audit of how athletes answer daily wellness questionnaires (SoccerMon open data, elite women's football) and a *leakage ladder* that shows how much the choice of validation scheme changes a readiness-prediction result.

The analysis plan is pre-specified: [`analysis_plan.md`](analysis_plan.md). It states that it was written on 11 December 2026 before the data were downloaded, and every later change is appended as a dated deviation. It was not filed with an external registry such as OSF, and the public history of this repository begins on 14 December 2026, so dates before then are the author's own record. A plain-language overview is in [`docs/project_overview.md`](docs/project_overview.md).

## Key findings

From 50<!--v:S1.players_total:d--> players in two teams over two seasons (17,008<!--v:derived.s1.report_days:,d--> report days). Details, intervals and caveats are in [`docs/results.md`](docs/results.md).

- **Some questions barely move.** Among the 49<!--v:S1.players_eligible:d--> players with at least 30<!--v:S1.min_reports:d--> reports, 31%<!--v:S1.items.stress.share_within_sd_lt_0.25:.0%--> give almost the same answer every day on stress (15<!--v:derived.s1.stress.n_low_sd:d--> of 49<!--v:S1.items.stress.players:d-->); on fatigue and soreness the figure is 2<!--v:S1.items.soreness.share_within_sd_lt_0.25:.0%-->–4%<!--v:S1.items.fatigue.share_within_sd_lt_0.25:.0%-->. The share depends on the threshold (8%<!--v:S1.items.stress.share_within_sd_lt_0.1:.0%--> to 61%<!--v:S1.items.stress.share_within_sd_lt_0.5:.0%--> for stress). The five items closely resemble the McLean et al. (2010) wellness questionnaire (same constructs, 1 = worst to 5 = best); the description of 3 as "normal" comes from the SoccerMon dataset paper. Stress and mood may reflect life outside training as much as training load; whether they respond to load was not tested here. For a player who always answers 3, a departure from her usual answer may carry more information than day-to-day spread; these data could not test this.
- **Missing reports cluster in runs of non-use (exploratory).** Reporting is more likely after a day with logged load, but a day with no session is recorded as zero load in this app, so "rest" and "not logged" look the same (consistent with Liu and Li, 2026, [*PLOS ONE* e0362663](https://doi.org/10.1371/journal.pone.0362663)). Missing reports cluster in runs of non-use rather than after hard days, which points to compliance rather than avoidance after heavy sessions.
- **Across players and within a player are different questions.** Fatigue and soreness correlate at r = 0.86<!--v:derived.s3.two_level.fatigue_soreness.r_between:.2f--> across player averages but only r = 0.33<!--v:derived.s3.two_level.fatigue_soreness.r_within:.2f--> from day to day within a player. Associations seen across a squad should not be applied to an individual.
- **A 7-day mean is a hard baseline to beat.** For next-day readiness, a simple 7-day mean does as well as ridge regression. Gradient boosting improves on it by 3.5<!--v:derived.s4.hgb.skill_vs_7day.min_v1_v5:.1%-->–8.9%<!--v:derived.s4.hgb.skill_vs_7day.max_v1_v5:.1%--> when both teams are in the training data, which is 0.03<!--v:derived.s4.hgb.gain_points.min_v1_v5:.2f-->–0.07<!--v:derived.s4.hgb.gain_points.max_v1_v5:.2f--> points on the 1–10 scale. When the player is held out, the interval includes zero (3.5%<!--v:derived.s4.v5.hgb.skill_vs_7day:.1%--> [−1.5<!--v:derived.s4.v5.hgb.skill_vs_7day.lo:.1%-->, 7.9<!--v:derived.s4.v5.hgb.skill_vs_7day.hi:.1%-->]), and when the model is moved to the other team the gain is 0.3%<!--v:derived.s4.v6.hgb.skill_vs_7day:.1%--> [−5.5<!--v:derived.s4.v6.hgb.skill_vs_7day.lo:.1%-->, 4.8<!--v:derived.s4.v6.hgb.skill_vs_7day.hi:.1%-->].
- **The validation scheme matters.** The pre-specified comparison, made on each scheme's own test rows, gave only weak support for a random split being optimistic. A post hoc comparison on the same test rows supports it for rolling-origin and held-out-player validation: gradient boosting's gain over the 7-day mean is 7.2%<!--v:derived.h1.same_rows.v1_v5.hgb.gain_base:.1%--> under a random split and 3.3%<!--v:derived.h1.same_rows.v1_v5.hgb.gain_other:.1%--> when the player is held out, so it roughly halves on this split, although the absolute difference is small. Only one random split was evaluated; in a reviewer check with five random seeds (not reproduced in this repository), the random-split gain was 5.3–7.5%<!--v-ignore: reviewer check, not reproduced in this repository-->, with the split used here near the top. A random split cannot evaluate player-level information: in an exploratory check, a deliberately planted leak showed only when a player was held out.
- **Response variability and forecast skill (S5): inconclusive.** The pre-specified comparison between groups has intervals that include zero. Descriptively, models beat the 7-day mean mainly for players whose answers vary from day to day. That pattern is sensitive to two players (removing the two most influential players raises the estimate in either group), and the groups partly track how variable readiness itself is.

![Skill in readiness prediction under six validation schemes](results/real/figures/s4_ladder.png)

*Same models, six validation schemes: skill over repeating the previous value, with 95% player-cluster bootstrap intervals.*

## Status

- [x] Pre-specified analysis plan, agent guardrails ([`AGENTS.md`](AGENTS.md))
- [x] Pipeline, 170 tests, known-answer checks on synthetic data with planted effects
- [x] Day-1 Go/No-Go on the real archive (GO)
- [x] Results on real data: [`docs/results.md`](docs/results.md), outputs in `results/real/`
- [x] S5 (does response variability change forecast skill?): specified as deviation D7 after S1–S4 had been seen but before it was run, approved by the owner (D11) and run on the real data; the primary comparison is inconclusive ([`docs/results.md`](docs/results.md), Section 6)
- [x] Internal evaluation and corrections, 17 December 2026: one code fix, corrected wording, paired intervals and supplementary analyses. These are recorded as deviation D13 and listed in [`docs/results.md`](docs/results.md), "D13 corrections".
- [ ] Write-up

Synthetic runs are smoke tests and are labelled as such on every figure.

## Questions

| | Question | Method |
|---|---|---|
| S1 | How much do the answers vary? | Per player × item: coverage, within-player SD, modal share, scale use, straight-lined and copied days |
| S2 | Are missing reports random? | Logistic model of "reported today" on the previous day's self-reported load (sRPE), player fixed effects, clustered SEs; exploratory follow-ups (D5) |
| S3 | Do relationships hold at both levels? | ICC(1) per item; correlations between player means vs. player-mean-centred values; mixed model |
| S4 | How hard is it to predict readiness? | Baselines (mean, player mean, persistence, 7-day mean) vs. ridge and gradient boosting under six validation schemes, with a player-cluster bootstrap and a permutation null |
| S5 | Does response variability change forecast skill? | S4 predictions under V4 and V5 split into tertiles of players' mean response entropy; model skill over baselines by group, with a within-group player-cluster bootstrap |

The six validation schemes (V1–V6): random rows, random rows with leaky preprocessing, chronological cut with a 7-day gap, monthly rolling origin, leave-one-player-out, leave-one-team-out.

## Data

SoccerMon subjective archive only (`subjective.zip`, 705.8 kB, Zenodo record 10033832, **CC BY 4.0**). Injury, illness, game-performance and GPS data are deliberately not used, and the loader refuses to open them. No data are stored in this repository. See [`DATA.md`](DATA.md) for attribution and the privacy rules applied to outputs.

## Run

```bash
pip install -e ".[dev]"
pytest                                                      # 170 tests; about 2 min, up to 10 min on small machines

# real data (needs network access to zenodo.org); write to a new folder to keep the committed results intact
python -m wsa.cli download       --dest data
python -m wsa.cli gonogo         --raw data/raw --archive data/subjective.zip --out results/repro
python -m wsa.cli run            --raw data/raw --archive data/subjective.zip --out results/repro
python -m wsa.cli s2-exploratory --raw data/raw --archive data/subjective.zip --out results/repro
python -m wsa.cli s5             --raw data/raw --archive data/subjective.zip --out results/repro --approved  # slowest step, up to ~15 min
python -m wsa.cli supplement     --raw data/raw --archive data/subjective.zip --out results/repro  # D13 tables

# synthetic smoke test (planted effects, not findings)
python -m wsa.cli synth --out data/synthetic
python -m wsa.cli run   --raw data/synthetic --out results/synthetic --synthetic
```

Or with make (default output folder `results/repro`): `make test`, `make all` (download, Go/No-Go, all analyses including S5 and the D13 supplement), `make synthetic`, `make check` (pre-publication check of the committed results; it needs a git checkout, because it lists tracked files with `git ls-files`).

Tested with Python 3.13, numpy 2.5, pandas 3.0, scikit-learn 1.9, statsmodels 0.15 and matplotlib 3.11.

The analysis commands (`run`, `s2-exploratory`, `s5`, `supplement`) append the commit, data MD5, seed and metrics to `<output folder>/run_log.jsonl` and scan their output folder for player identifiers before reporting success; `gonogo` writes its own report.

Note on the committed log: `results/real/run_log.jsonl` is append-only. Its first ten entries (11 December 2026) record the commit hash `dc51695-dirty` from the project's earlier local development history, which is not public, and keep their original Turkish labels; nothing in this repository can verify them. All outputs were later regenerated in this repository, with numerical results identical to those entries; the latest entries record commit `d48b432`. Earlier entries from 14 December 2026 marked `-dirty` were written while output files under `results/` were uncommitted; the dirty check now ignores `results/`. The archive can be checked against the MD5 in `src/wsa/config.py`.

## Prior work and what is different

See [`docs/prior_work.md`](docs/prior_work.md) for a short summary and [`docs/literature_review.md`](docs/literature_review.md) for the full literature review. In short: most existing SoccerMon work uses the wellness scores as inputs to injury, readiness or load prediction, and one study touches on item-level measurement properties as a by-product. This project examines how the questionnaire is answered and reports what a validation choice does to a result, with simple baselines (previous value and seven-day mean) as the yardstick.

## Licence

Code: MIT (see [`LICENSE`](LICENSE)); to cite this repository, use [`CITATION.cff`](CITATION.cff) (GitHub shows it as "Cite this repository"). Data: CC BY 4.0, © the SoccerMon authors; cite Midoglu et al. (2024), *Scientific Data* 11, 553. Third-party work and the licence status of the projects consulted: [`THIRD_PARTY.md`](THIRD_PARTY.md).
