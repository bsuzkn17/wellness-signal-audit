"""Unit checks for the D13 corrections: longest run, README-number guard, same-row and
mixed-model edge cases. Privacy and MD5-gate tests stay in test_d13.py."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from wsa import supplement
from wsa.audit import _longest_run

_spec = importlib.util.spec_from_file_location(
    "prepublish_check", Path(__file__).resolve().parents[1] / "scripts" / "prepublish_check.py")
prepublish_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepublish_check)


def test_longest_run_resets_at_missing_day():
    assert _longest_run(pd.Series([3, np.nan, np.nan, np.nan, np.nan, 3, 3])) == 2


def test_longest_run_counts_consecutive_days():
    assert _longest_run(pd.Series([2, 2, 2, np.nan, 2])) == 3


def test_longest_run_edge_cases():
    assert _longest_run(pd.Series([np.nan, np.nan])) == 0
    assert _longest_run(pd.Series([np.nan, 4, np.nan])) == 1
    assert _longest_run(pd.Series([1, 2, 1])) == 1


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
