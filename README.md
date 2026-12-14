# wellness-signal-audit

**What does "I'm tired" measure?** A measurement-quality audit of athlete wellness self-reports (SoccerMon) and a *leakage ladder* that shows how much the choice of validation scheme changes a readiness-prediction result.

> Türkçe özet: Bu proje, elit kadın futbolcuların günlük wellness anketlerini (yorgunluk, hazırlık, uyku, stres…) bir *ölçüm aracı* olarak denetler: yanıtlar ne kadar bilgi taşıyor, eksiklik rastgele mi, ilişkiler oyuncu-içi ve oyuncular-arası düzeyde aynı mı? Ardından aynı modeli altı farklı doğrulama şemasıyla değerlendirip "dünkü değeri tahmin et" bazına göre gerçek becerinin ne kadar olduğunu gösterir. Analiz planı veriye bakmadan önce yazıldı: [`analysis_plan.md`](analysis_plan.md).

## Status

- [x] Pre-registered analysis plan, agent guardrails ([`AGENTS.md`](AGENTS.md))
- [x] Pipeline, 34 tests, known-answer checks on synthetic data with planted effects
- [x] Day-1 Go/No-Go on the real archive (GO)
- [x] Results on real data: [`docs/sonuclar.md`](docs/sonuclar.md), outputs in `results/real/`
- [ ] S5 (does item-level response variability change forecast quality?): pre-registered as deviation D7 in [`analysis_plan.md`](analysis_plan.md); code and tests exist, **not yet run on the real data** (`wsa.cli s5` refuses to run on real data without `--approved`, to be set only after the owner approves D7)
- [ ] Write-up

Synthetic runs are smoke tests and are labelled as such on every figure.

## Questions

| | Question | Method |
|---|---|---|
| S1 | How much information do the answers carry? | Per player × item: coverage, within-player SD, modal share, scale use, straight-lined and copied days |
| S2 | Is not-reporting random? | Logistic model of "reported today" on the previous day's load, player fixed effects, clustered SEs |
| S3 | Do relationships hold at both levels? | ICC(1) per item; correlations between player means vs. person-centred values; mixed model |
| S4 | How hard is predicting readiness, honestly? | Baselines (mean, player mean, persistence, 7-day mean) vs. ridge and gradient boosting under six validation schemes, with a player-cluster bootstrap and a permutation null |

The six validation schemes (V1–V6): random rows, random rows with leaky preprocessing, chronological cut with a 7-day gap, monthly rolling origin, leave-one-player-out, leave-one-team-out.

## Data

SoccerMon subjective archive only (`subjective.zip`, 705.8 kB, Zenodo record 10033832, **CC BY 4.0**). Injury, illness, game-performance and GPS data are deliberately not used, and the loader refuses to open them. No data is stored in this repository. See [`DATA.md`](DATA.md) for attribution and the privacy rules applied to outputs.

## Run

```bash
pip install -e ".[dev]"
pytest                                                      # 34 tests, about 1–2 min

# real data (needs network access to zenodo.org)
python -m wsa.cli download --dest data
python -m wsa.cli gonogo --raw data/raw --archive data/subjective.zip --out results/real
python -m wsa.cli run    --raw data/raw --archive data/subjective.zip --out results/real

# synthetic smoke test (planted effects, not findings)
python -m wsa.cli synth --out data/synthetic
python -m wsa.cli run   --raw data/synthetic --out results/synthetic --synthetic
```

Or with make: `make test`, `make all` (download, Go/No-Go, analysis), `make synthetic`.

Every run appends commit, data MD5, seed and metrics to `results/<run>/run_log.jsonl`, and every output folder is scanned for player identifiers before the run reports success.

Note on the committed log: `results/real/run_log.jsonl` records the commit id `dc51695-dirty`, which refers to the project's earlier local development history and is not part of this repository (the log is append-only and was left unedited). Results can be regenerated from the code and the archive checked against the MD5 in `wsa/config.py`.

## Prior work and what is different

See [`docs/prior_work.md`](docs/prior_work.md) for a short summary and [`docs/literatur_ve_ozgunluk.md`](docs/literatur_ve_ozgunluk.md) for the full literature review. In short: most existing SoccerMon work uses the wellness scores as inputs to injury, readiness or load prediction, and one study touches on item-level measurement properties as a side result. This project treats the questionnaire as a measurement instrument and reports what a validation choice does to a result, with persistence as the yardstick.

## License

Third-party work and licence status of the projects consulted: [`THIRD_PARTY.md`](THIRD_PARTY.md).


Code: MIT (see [`LICENSE`](LICENSE)). Data: CC BY 4.0, © the SoccerMon authors; cite Midoglu et al. (2024), *Scientific Data* 11, 553.
