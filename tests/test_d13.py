import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from wsa import cli, config, decompose, features, ladder, privacy, s5, supplement
from wsa.audit import _longest_run

def test_longest_run_resets_at_missing_day():
    assert _longest_run(pd.Series([3, np.nan, np.nan, np.nan, np.nan, 3, 3])) == 2

def test_longest_run_counts_consecutive_days():
    assert _longest_run(pd.Series([2, 2, 2, np.nan, 2])) == 3

def test_longest_run_edge_cases():
    assert _longest_run(pd.Series([np.nan, np.nan])) == 0
    assert _longest_run(pd.Series([np.nan, 4, np.nan])) == 1
    assert _longest_run(pd.Series([1, 2, 1])) == 1


# ---- Task 3: S4 supplementary metrics ----


@pytest.fixture(scope="module")
def preds_with_date(grid, daily_load):
    table = features.build(grid, daily_load)
    return table, ladder.run_predictions(table, exploratory=False, keep_date=True)


def test_run_predictions_default_columns_unchanged(preds_with_date):
    table, with_date = preds_with_date
    assert "date" in with_date.columns
    assert "date" not in ladder.run_predictions(table, exploratory=False).columns


def test_paired_skill_matches_point_and_brackets_ci(preds_with_date):
    out = supplement.paired_skill(preds_with_date[1], n_boot=50)
    assert len(out) > 0 and "player" not in out.columns
    privacy.check_frame(out)
    for r in out.itertuples():
        assert r.skill == pytest.approx(1 - r.mae_method / r.mae_ref, abs=1e-12)
        assert r.mae_gain_points == pytest.approx(r.mae_ref - r.mae_method, abs=1e-12)
        assert r.skill_ci_lo <= r.skill <= r.skill_ci_hi


def test_same_row_comparison_uses_shared_rows(preds_with_date):
    preds = preds_with_date[1]
    out = supplement.same_row_comparison(preds, n_boot=50)
    privacy.check_frame(out)
    assert "player" not in out.columns
    assert len(out) > 0
    sizes = preds.groupby("scheme").size()
    for r in out.itertuples():
        assert 0 < r.n_shared <= min(sizes[r.base], sizes[r.scheme])
        assert r.delta_mae == pytest.approx(r.mae_other - r.mae_base, abs=1e-12)
        assert r.delta_ci_lo <= r.delta_mae <= r.delta_ci_hi


def test_integer_forecasts_rates_in_range(preds_with_date):
    out = supplement.integer_forecasts(preds_with_date[1])
    privacy.check_frame(out)
    assert len(out) > 0
    for r in out.itertuples():
        assert 0 <= r.exact_rate <= r.within1_rate <= 1
    # persistence is an integer except on fallback rows (no last observation -> player mean), so test on true-integer rows
    preds = preds_with_date[1]
    int_rows = preds[np.isclose(preds["B2_persistence"], preds["B2_persistence"].round())]
    b2 = supplement.integer_forecasts(int_rows).query("method == 'B2_persistence'")
    assert len(b2) > 0
    for r in b2.itertuples():
        assert r.mae_rounded == pytest.approx(r.mae, abs=1e-12)


# ---- Task 4: S5 influence and S1/S3 supplementary statistics ----


def test_s5_influence_brackets(preds_with_date, grid):
    groups = s5.entropy_groups(grid)
    out = supplement.s5_influence(preds_with_date[1], groups)
    privacy.check_frame(out)
    assert "player" not in out.columns
    assert len(out) > 0
    assert set(out["group"]) <= {"low", "high"}
    for r in out.itertuples():
        assert r.jackknife_min <= r.jackknife_max or r.n_players < 3
        if r.n_players >= 3:
            assert r.jackknife_min - 1e-12 <= r.skill_full <= r.jackknife_max + 1e-12


def test_mixed_models_all_matches_prespecified_fatigue(grid):
    out = supplement.mixed_models_all(grid)
    privacy.check_frame(out)
    assert "player" not in out.columns
    assert len(out) == len(config.WELLNESS_ITEMS) - 1
    assert "readiness" not in set(out["predictor"])
    fat = out[out["predictor"] == "fatigue"].iloc[0]
    assert fat["beta_within"] == pytest.approx(decompose.mixed_model(grid)["beta_within"], abs=1e-8)


def test_icc_bootstrap_brackets_point(grid):
    out = supplement.icc_bootstrap(grid, n_boot=50)
    privacy.check_frame(out)
    assert list(out["item"]) == list(config.WELLNESS_ITEMS)
    assert np.isfinite(out[["icc1", "ci_lo", "ci_hi"]].to_numpy()).all()
    for r in out.itertuples():
        assert r.ci_lo <= r.icc1 <= r.ci_hi
        assert r.icc1 == pytest.approx(decompose.icc1(grid, r.item), abs=1e-12)


def test_no_exclusion_sensitivity_shape(grid):
    out = supplement.no_exclusion_sensitivity(grid)
    privacy.check_frame(out)
    assert "player" not in out.columns
    assert len(out) == len(config.WELLNESS_ITEMS)
    assert (out["n_players_all"] >= out["n_players_eligible"]).all()
    for col in ("share_low_sd_eligible", "share_low_sd_all"):
        v = out[col].dropna()
        assert ((v >= 0) & (v <= 1)).all()
    nan_items = out[~out["item"].isin(config.SD_THRESHOLD_ITEMS)]
    assert nan_items["share_low_sd_all"].isna().all()


# ---- Task 5: CLI `supplement` ----

D13_TABLES = [
    "d13_skill_vs_7day_mean", "d13_same_row_h1", "d13_integer_forecasts", "d13_s5_influence",
    "d13_s3_mixed_models", "d13_s3_icc_ci", "d13_no_exclusion_sensitivity",
]


def test_supplement_cli_on_synthetic(synth_dir, tmp_path):
    root, _ = synth_dir
    out = tmp_path / "out"
    cli.main(["supplement", "--raw", str(root), "--out", str(out), "--synthetic", "--n-boot", "20"])
    for name in D13_TABLES:
        assert (out / "tables" / f"{name}.csv").exists(), name
    assert privacy.check_output_dir(out) == []
    last = json.loads((out / "run_log.jsonl").read_text().strip().splitlines()[-1])
    assert last["step"] == "D13_supplement"
    assert set(last["payload"]) == set(D13_TABLES)


def test_supplement_refuses_wrong_md5(synth_dir, tmp_path):
    root, _ = synth_dir
    fake = tmp_path / "fake.zip"
    fake.write_bytes(b"not the archive")
    with pytest.raises(SystemExit, match="MD5"):
        cli.main(["supplement", "--raw", str(root), "--out", str(tmp_path / "o"), "--archive", str(fake)])


# ---- Task 6: pre-publication README number guard ----

_spec = importlib.util.spec_from_file_location(
    "prepublish_check", Path(__file__).resolve().parents[1] / "scripts" / "prepublish_check.py")
prepublish_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepublish_check)


def test_readme_numbers_all_present():
    readme = "## Key findings\n- 31% and 0.86\n## Status\n- 99%"
    assert prepublish_check.readme_numbers_missing(readme, "…31%…0.86…") == []


def test_readme_numbers_missing_reported():
    assert prepublish_check.readme_numbers_missing("## Key findings\n- 42%\n", "nothing") == ["42%"]


def test_readme_numbers_range_and_single_digit():
    readme = "## Key findings\n- 3.5–8.9% over 5 players\n"
    assert prepublish_check.readme_numbers_missing(readme, "3.5–8.9%") == []
    assert prepublish_check.readme_numbers_missing(readme, "x") == ["3.5–8.9%"]


def test_key_findings_section_missing_heading():
    assert prepublish_check.key_findings_section("## Status\n- 1.5\n") is None
    assert prepublish_check.key_findings_section("## Key findings\n- a\n## Status\n") == "- a\n"


def test_check_readme_numbers_fails_without_heading(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("## Overview\n- 31%\n", encoding="utf-8")
    (tmp_path / "docs/results.md").write_text("31%", encoding="utf-8")
    monkeypatch.setattr(prepublish_check, "ROOT", tmp_path)
    ok, detail = prepublish_check.check_readme_numbers()
    assert not ok and "Key findings" in detail


# ---- D13 follow-up ----
def _toy_preds(v3_dates_offset: int) -> pd.DataFrame:
    """Two players, V1 and V3 rows; V3 dates shifted so that they may or may not overlap V1."""
    rows = []
    for scheme, offset in (("V1", 0), ("V3", v3_dates_offset)):
        for p in ("p1", "p2"):
            for d in range(5):
                rows.append({"scheme": scheme, "fold": 0, "player": p,
                             "date": pd.Timestamp("2026-01-01") + pd.Timedelta(days=d + offset),
                             "y": 5.0 + d % 2, "B3_lag_mean": 5.5, "M1_ridge": 5.2, "M2_hgb": 5.4})
    return pd.DataFrame(rows)


def test_same_row_comparison_skips_pair_without_shared_rows():
    out = supplement.same_row_comparison(_toy_preds(100), others=("V3",), n_boot=10)
    assert out.empty or not (out["scheme"] == "V3").any()


def test_same_row_comparison_keeps_pair_with_shared_rows():
    out = supplement.same_row_comparison(_toy_preds(0), others=("V3",), n_boot=10)
    assert (out["scheme"] == "V3").any()


def test_mixed_models_all_raises_when_prespecified_fit_fails(grid, monkeypatch):
    def fail_ri(d, outcome, re_formula):
        if re_formula is None:
            raise RuntimeError("random-intercept fit failed")
        raise AssertionError("not reached")
    monkeypatch.setattr(supplement, "_mixed_fit", fail_ri)
    with pytest.raises(RuntimeError, match="random-intercept"):
        supplement.mixed_models_all(grid)


def test_mixed_models_all_random_slope_failure_gives_nan(grid, monkeypatch):
    real = supplement._mixed_fit
    def fail_rs(d, outcome, re_formula):
        if re_formula is not None:
            raise RuntimeError("random-slope fit failed")
        return real(d, outcome, re_formula)
    monkeypatch.setattr(supplement, "_mixed_fit", fail_rs)
    out = supplement.mixed_models_all(grid)
    assert out["beta_within"].notna().all()
    assert out["beta_within_rs"].isna().all()


def test_readme_numbers_minus_sign_is_significant():
    readme = "## Key findings\n- interval [\u22121.5, 7.9]\n"
    assert prepublish_check.readme_numbers_missing(readme, "interval [1.5, 7.9]") == ["\u22121.5"]
    assert prepublish_check.readme_numbers_missing(readme, "interval [\u22121.5, 7.9]") == []


def test_readme_numbers_no_partial_match_inside_longer_number():
    readme = "## Key findings\n- r = 0.31 and 31%\n"
    assert prepublish_check.readme_numbers_missing(readme, "r = 0.316 and 131%") == ["0.31", "31%"]
    assert prepublish_check.readme_numbers_missing(readme, "r = 0.31. Share 31%.") == []
