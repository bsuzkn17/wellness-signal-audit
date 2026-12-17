# AGENTS.md — rules for AI coding agents in this repository

This project audits self-reported wellness data from the SoccerMon dataset and measures how evaluation choices change prediction results. The human owner makes all scientific decisions. Agents write code, tests and figures under the rules below. If a rule blocks the task, stop and report; do not work around it.

## Data handling

1. **Never commit data.** Raw files, extracted archives and derived tables stay under `data/` (git-ignored). The repository contains code, tests, the analysis plan and aggregate figures only.
2. **Never read the excluded folders.** `injury/`, `illness/`, `game-performance/` and all objective (GPS) archives are out of scope. `wsa.io` refuses these paths and a test enforces it. Do not remove that guard.
3. **Do not load raw data into your context.** Run scripts that print schemas, shapes, counts and missingness summaries. Do not print rows, player IDs or per-player date series.
4. **No player identifiers in outputs.** Every figure and table in `results/` must pass the checks in `wsa.privacy` (`check_frame`, `check_figure`, `check_output_dir`). Player-level distributions are shown sorted and unlabelled. No per-player time series, no calendar views per player.
5. **Verify the download.** The archive MD5 must match the value in `src/wsa/config.py` before any analysis runs.

## Analysis discipline

6. **The analysis plan is frozen.** `analysis_plan.md` was written before the data were seen. Implement it as written. Any change is appended to its "Deviations" section with date and reason; never edit earlier text.
7. **Preprocessing is learned on training rows only.** Scaling, imputation, player means and any threshold come from the training fold. Use `wsa.splits` and the pipeline helpers; do not compute statistics on the full table before splitting, except in the explicitly labelled leaky arms (V1/V2).
8. **Baselines first.** Report persistence (previous value) and player-mean baselines next to every model. A model result without its baseline is not a result.
9. **No tuning on test folds.** Hyperparameters are chosen with inner validation inside the training fold.
10. **Shuffled-target sanity check.** Each split scheme must pass the within-player shuffled-target test (skill near zero). If it fails, stop: there is a leak. *(Superseded by the amendment to rule 10 below.)*
11. **Do not change tests to make them pass.** Files under `tests/` that check leakage, privacy and schema may only be changed by the human owner. If a test fails, fix the code or report the failure.
12. **Log every run.** `wsa.runlog` appends commit hash, data MD5, seed and metrics to `results/<run>/run_log.jsonl`. Do not delete or rewrite that file.

## Reporting

13. Report what was run and what was found, including null results. Do not describe synthetic-data runs as findings about the real data.
14. Do not write claims about which direction of a scale is "good" unless the scale direction is documented (see the analysis plan, Go/No-Go item 6).
15. Every result number in the README key findings carries a key comment (`NUMBER<!--v:KEY:FORMAT-->`) resolved against `results/real` by `wsa.registry`; numbers with no source in the repository carry `<!--v-ignore: reason-->`. Change a number only by re-running the analysis; never edit the number and keep the old key. A key must never be replaced by `v-ignore` to silence a mismatch. The same applies to section 0 of `docs/results.md`, checked by "Keyed numbers in results.md key findings".

## Amendments

- **Rule 10 (11 December 2026, deviation D1 in `analysis_plan.md`):** the null test permutes the target across *all rows* and compares the ridge with the training mean; skill ≥ 0.02 indicates a leak. The within-player shuffle named above is not a valid null (the player's level stays legitimately predictable). The V1 positive control (player-mean feature from all rows vs. training rows only) must stay in place.
- **Rule 11 note:** the null test in `tests/test_leakage.py` was redesigned by the agent that first wrote it, before owner review and before any real data were seen, because its logic was wrong (not to make code pass). The owner should review that test.
- **Rule 11 note (14 December 2026):** at the owner's request, the docstring of `test_shuffled_target_gives_no_skill` in `tests/test_leakage.py` was changed from Turkish to English ("deviation D1"). The test logic was not changed.
- **Rule 8 note:** the player-mean baseline (B1) is computed for every scheme and reported in `results/real/tables/s4_ladder_metrics.csv`; the summary tables in `docs/results.md` show the persistence and 7-day-mean baselines.
- **Rule 11 note (17 December 2026):** with the owner's explicit approval, `test_real_run_requires_approval` in `tests/test_s5.py` was changed so that it reaches the `--approved` gate (the MD5 is patched to match a fake archive) and matches the error message; previously it stopped at the MD5 check and would have passed without the gate (deviation D13). New tests for D13 are in `tests/test_d13.py`.
- **Rule 11 clarification (17 December 2026):** Owner-only test files are strictly those under `tests/` that enforce leakage (e.g., `tests/test_leakage.py`), privacy (`wsa.privacy` checks), schema, and the Rule 2 excluded-folder guard (`wsa.io`); agents may run them and report suggestions, but may not edit them without explicit owner approval. All other test files under `tests/` (such as keyed-number/registry tests, CLI/pipeline tests, and helper unit tests) may be refactored for cleanliness (e.g., imports, fixtures, deduplication) or strengthened with additional assertions/edge cases, subject to review. Under no circumstances may any test be weakened to make code pass (no removed assertions, relaxed tolerances, `skip`/`xfail`, or `v-ignore` workarounds).
- **Rule 11 note (17 December 2026):** with the owner's explicit approval, three protected test files were edited without weakening any test: in `tests/test_s5.py`, two in-function imports in `test_real_run_requires_approval` were moved to the top of the file; in `tests/test_d13.py`, the imports were consolidated, the section-banner comments were removed, and 14 unit checks (longest run, README-number guard, same-row and mixed-model edge cases) were moved verbatim to the new, non-protected `tests/test_d13_checks.py`, while the privacy and MD5-gate tests stay in `tests/test_d13.py`; in `tests/test_audit_and_stats.py`, `test_summary_has_no_player_ids` kept its assertion and gained one that scans the whole summary with `wsa.privacy.ID_PATTERN`. The number of tests is unchanged (166).
