# wellness-signal-audit

**What does "I'm tired" measure?** An audit of how athletes answer daily wellness questionnaires (SoccerMon open data, elite women's football) and a *leakage ladder* that shows how much the choice of validation scheme changes a readiness-prediction result.

The analysis plan is pre-specified: [`analysis_plan.md`](analysis_plan.md). It states that it was written on 11 December 2026 before the data were downloaded, and every later change is appended as a dated deviation. It was not filed with an external registry such as OSF, and the public history of this repository begins on 14 December 2026, so dates before then are the author's own record. A plain-language overview is in [`docs/project_overview.md`](docs/project_overview.md).

## Status

- [x] Pre-specified analysis plan, agent guardrails ([`AGENTS.md`](AGENTS.md))
- [x] Pipeline, 34 tests, known-answer checks on synthetic data with planted effects
- [x] Day-1 Go/No-Go on the real archive (GO)
- [x] Results on real data: [`docs/results.md`](docs/results.md), outputs in `results/real/`
- [x] S5 (does response variability change forecast skill?): specified as deviation D7 after S1–S4 had been seen but before it was run, approved by the owner (D11) and run on the real data; the primary comparison is inconclusive ([`docs/results.md`](docs/results.md), Section 6)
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
pytest                                                      # 34 tests; about 1.5 min, up to 10 min on small machines

# real data (needs network access to zenodo.org); write to a new folder to keep the committed results intact
python -m wsa.cli download       --dest data
python -m wsa.cli gonogo         --raw data/raw --archive data/subjective.zip --out results/repro
python -m wsa.cli run            --raw data/raw --archive data/subjective.zip --out results/repro
python -m wsa.cli s2-exploratory --raw data/raw --archive data/subjective.zip --out results/repro
python -m wsa.cli s5             --raw data/raw --archive data/subjective.zip --out results/repro --approved

# synthetic smoke test (planted effects, not findings)
python -m wsa.cli synth --out data/synthetic
python -m wsa.cli run   --raw data/synthetic --out results/synthetic --synthetic
```

Or with make (default output folder `results/repro`): `make test`, `make all` (download, Go/No-Go, all analyses including S5), `make synthetic`, `make check` (pre-publication check of the committed results).

Tested with Python 3.13, numpy 2.5, pandas 3.0, scikit-learn 1.9, statsmodels 0.15 and matplotlib 3.11.

The analysis commands (`run`, `s2-exploratory`, `s5`) append the commit, data MD5, seed and metrics to `<output folder>/run_log.jsonl` and scan their output folder for player identifiers before reporting success; `gonogo` writes its own report.

Note on the committed log: `results/real/run_log.jsonl` is append-only. Its first ten entries (11 December 2026) record the commit hash `dc51695-dirty` from the project's earlier local development history, which is not public, and keep their original Turkish labels; nothing in this repository can verify them. All outputs were later regenerated in this repository, with numerical results identical to those entries; the latest entries record commit `d48b432`. Earlier entries from 14 December 2026 marked `-dirty` were written while output files under `results/` were uncommitted; the dirty check now ignores `results/`. The archive can be checked against the MD5 in `src/wsa/config.py`.

## Prior work and what is different

See [`docs/prior_work.md`](docs/prior_work.md) for a short summary and [`docs/literature_review.md`](docs/literature_review.md) for the full literature review. In short: most existing SoccerMon work uses the wellness scores as inputs to injury, readiness or load prediction, and one study touches on item-level measurement properties as a by-product. This project examines how the questionnaire is answered and reports what a validation choice does to a result, with simple baselines (previous value and seven-day mean) as the yardstick.

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Data: CC BY 4.0, © the SoccerMon authors; cite Midoglu et al. (2024), *Scientific Data* 11, 553. Third-party work and the licence status of the projects consulted: [`THIRD_PARTY.md`](THIRD_PARTY.md).
