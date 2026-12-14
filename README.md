# wellness-signal-audit

**What does "I'm tired" measure?** A measurement-quality audit of athlete wellness self-reports (SoccerMon) and a *leakage ladder* that shows how much the choice of validation scheme changes a readiness-prediction result.

The analysis plan was written and frozen before the data were seen: [`analysis_plan.md`](analysis_plan.md). It is pre-specified and dated within the document and its version history; it was not filed with an external registry such as OSF. A plain-language overview is in [`docs/project_overview.md`](docs/project_overview.md).

## Status

- [x] Pre-registered analysis plan, agent guardrails ([`AGENTS.md`](AGENTS.md))
- [x] Pipeline, 34 tests, known-answer checks on synthetic data with planted effects
- [x] Day-1 Go/No-Go on the real archive (GO)
- [x] Results on real data: [`docs/results.md`](docs/results.md), outputs in `results/real/`
- [x] S5 (does response variability change forecast skill?): specified as deviation D7 in [`analysis_plan.md`](analysis_plan.md) before it was run, approved by the owner (D11) and run on the real data; results in [`docs/results.md`](docs/results.md), Section 6
- [ ] Write-up

Synthetic runs are smoke tests and are labelled as such on every figure.

## Questions

| | Question | Method |
|---|---|---|
| S1 | How much information do the answers carry? | Per player × item: coverage, within-player SD, modal share, scale use, straight-lined and copied days |
| S2 | Are missing reports random? | Logistic model of "reported today" on the previous day's load, player fixed effects, clustered SEs |
| S3 | Do relationships hold at both levels? | ICC(1) per item; correlations between player means vs. player-mean-centred values; mixed model |
| S4 | How hard is it to predict readiness? | Baselines (mean, player mean, persistence, 7-day mean) vs. ridge and gradient boosting under six validation schemes, with a player-cluster bootstrap and a permutation null |
| S5 | Does response variability change forecast skill? | S4 predictions under V4 and V5 split into tertiles of players' mean response entropy; model skill over baselines by group, with a within-group player-cluster bootstrap |

The six validation schemes (V1–V6): random rows, random rows with leaky preprocessing, chronological cut with a 7-day gap, monthly rolling origin, leave-one-player-out, leave-one-team-out.

## Data

SoccerMon subjective archive only (`subjective.zip`, 705.8 kB, Zenodo record 10033832, **CC BY 4.0**). Injury, illness, game-performance and GPS data are deliberately not used, and the loader refuses to open them. No data are stored in this repository. See [`DATA.md`](DATA.md) for attribution and the privacy rules applied to outputs.

## Run

```bash
pip install -e ".[dev]"
pytest                                                      # 34 tests, about 1–2 min

# real data (needs network access to zenodo.org)
python -m wsa.cli download --dest data
python -m wsa.cli gonogo --raw data/raw --archive data/subjective.zip --out results/real
python -m wsa.cli run    --raw data/raw --archive data/subjective.zip --out results/real
python -m wsa.cli s5     --raw data/raw --archive data/subjective.zip --out results/real --approved

# synthetic smoke test (planted effects, not findings)
python -m wsa.cli synth --out data/synthetic
python -m wsa.cli run   --raw data/synthetic --out results/synthetic --synthetic
```

Or with make: `make test`, `make all` (download, Go/No-Go, analysis), `make synthetic`.

Every run appends commit, data MD5, seed and metrics to `results/<run>/run_log.jsonl`, and every output folder is scanned for player identifiers before the run reports success.

Note on the committed log: `results/real/run_log.jsonl` is append-only. Its first ten entries (11 December 2026) record the commit hash `dc51695-dirty` from the project's earlier local development history, which is not part of this repository, and keep their original Turkish labels. The outputs were regenerated on 14 December 2026 from commit `7eca1ec` of this repository; all numerical results were identical to the earlier run. The `-dirty` suffix appears because each run writes its output files into the working tree before it logs, not because the code differed from the commit. The archive can be checked against the MD5 in `src/wsa/config.py`.

## Prior work and what is different

See [`docs/prior_work.md`](docs/prior_work.md) for a short summary and [`docs/literature_review.md`](docs/literature_review.md) for the full literature review. In short: most existing SoccerMon work uses the wellness scores as inputs to injury, readiness or load prediction, and one study touches on item-level measurement properties as a by-product. This project treats the questionnaire as a measurement instrument and reports what a validation choice does to a result, with simple baselines (previous value and seven-day mean) as the yardstick.

## Licence

Third-party work and licence status of the projects consulted: [`THIRD_PARTY.md`](THIRD_PARTY.md).


Code: MIT (see [`LICENSE`](LICENSE)). Data: CC BY 4.0, © the SoccerMon authors; cite Midoglu et al. (2024), *Scientific Data* 11, 553.
