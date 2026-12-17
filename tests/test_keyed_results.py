"""Registry keys for the results.md key findings (S5)."""
import shutil
from pathlib import Path

import pandas as pd
import pytest

from wsa.keyed import format_value
from wsa.registry import build_registry

RES = Path(__file__).resolve().parents[1] / "results/real"


def test_registry_s5_keys():
    r = build_registry(RES)
    assert format_value(r["derived.s5.v4.hgb.contrast_low_minus_high"], ".3f") == "-0.070"
    assert format_value(r["derived.s5.groups.mean_size"], ".0f") == "16"
    assert format_value(r["derived.s5.influence.v4.high.skill_without_top_k"], ".3f") == "0.103"
    assert format_value(r["derived.s5.influence.v5.high.skill_without_top_k"], ".3f") == "0.094"


def test_s5_contrast_same_at_reported_precision():
    r = build_registry(RES)
    assert format_value(r["derived.s5.v4.hgb.contrast_low_minus_high"], ".3f") == \
        format_value(r["derived.s5.v5.hgb.contrast_low_minus_high"], ".3f")


def test_registry_s5_missing_row_raises(tmp_path):
    dst = tmp_path / "real"
    shutil.copytree(RES, dst)
    p = dst / "tables/s5_contrast.csv"
    df = pd.read_csv(p)
    df[df["scheme"] != "V5"].to_csv(p, index=False)
    with pytest.raises(KeyError, match="derived.s5.v5.hgb.contrast_low_minus_high"):
        build_registry(dst)


from wsa.keyed import (  # noqa: E402
    RESULTS_KEY_FINDINGS_ALLOWLIST,
    unkeyed_numbers,
    unkeyed_numbers_with_lines,
)


def test_list_markers_exempt_but_line_start_numbers_kept():
    assert unkeyed_numbers("1. **A** has 31% x\n2) b\n   3. c", {}) == ["31%"]
    assert unkeyed_numbers("0.86 is r\n2.5x faster\n12.\nRatio 2. Then", {}) == [
        "0.86", "2.5", "12", "2"]
    assert unkeyed_numbers_with_lines("1. a\n2. b 7%", {}) == [("7%", 2)]


def test_results_allowlist_entries():
    assert len(RESULTS_KEY_FINDINGS_ALLOWLIST) == 6
    assert all(r.strip() for r in RESULTS_KEY_FINDINGS_ALLOWLIST.values())


import importlib.util  # noqa: E402

from wsa.keyed import check_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs/results.md"

_spec = importlib.util.spec_from_file_location(
    "prepublish_check", ROOT / "scripts" / "prepublish_check.py")
prepublish_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepublish_check)


def _section() -> str:
    return prepublish_check.results_key_findings_section(RESULTS.read_text(encoding="utf-8"))


def test_real_results_key_findings_pass():
    report = check_text(_section(), build_registry(RES), RESULTS_KEY_FINDINGS_ALLOWLIST)
    assert report.ok, (report.mismatches, report.unknown_keys, report.unkeyed, report.errors)
    assert report.verified == 30
    assert len(report.ignored) == 1


def _swap_values(s: str) -> str:
    return s.replace("0.86<!--", "0.33<!--", 1).replace("0.33<!--v:derived.s3.two_level.fatigue_soreness.r_within",
                                                        "0.86<!--v:derived.s3.two_level.fatigue_soreness.r_within", 1)


@pytest.mark.parametrize("mutate,field,expected", [
    (lambda s: s.replace("17,008<!--", "17,009<!--", 1), "mismatches", 1),
    (_swap_values, "mismatches", 2),
    (lambda s: s.replace("0.249<!--v:S2.coef_log_load_prev:.3f-->", "0.249", 1), "unkeyed", ["0.249"]),
    (lambda s: s.replace("S2.coef_log_load_prev", "S2.does_not_exist", 1), "unknown_keys",
     ["S2.does_not_exist"]),
    (lambda s: s.replace("1. ", "1. In 12% of nights. ", 1), "unkeyed", ["12%"]),
])
def test_results_seeded_mutations_fail(mutate, field, expected):
    base = _section()
    registry = build_registry(RES)
    assert check_text(base, registry, RESULTS_KEY_FINDINGS_ALLOWLIST).ok
    mutated = mutate(base)
    assert mutated != base
    report = check_text(mutated, registry, RESULTS_KEY_FINDINGS_ALLOWLIST)
    value = getattr(report, field)
    if isinstance(expected, int):
        assert len(value) == expected
    else:
        assert value == expected


def test_check_keyed_results_reports_counts():
    ok, detail = prepublish_check.check_keyed_results()
    assert ok, detail
    assert detail.startswith("30 keyed numbers verified, 1 exempt with reason")


def test_presence_check_ignores_results_comment_digits():
    assert prepublish_check.readme_numbers_missing(
        "## Key findings\n- 0.25\n", "x<!--v:a_lt_0.25:.0%-->") == ["0.25"]


def test_results_failure_names_results_md_line():
    ok, detail = prepublish_check._keyed_section_check("x 12%\n", 10, {}, "results.md")
    assert ok is False
    assert "unkeyed number 12% (results.md line 11)" in detail
