"""Fix-wave tests for the keyed-number check (coverage, line numbers, registry pins)."""

import importlib.util
import shutil
from pathlib import Path

import pandas as pd
import pytest

from wsa.keyed import README_ALLOWLIST, check_text, parse_annotations, unkeyed_numbers
from wsa.registry import build_registry

_ROOT = Path(__file__).resolve().parents[1]
_RES = _ROOT / "results" / "real"
_spec = importlib.util.spec_from_file_location("prepublish_check_fix", _ROOT / "scripts" / "prepublish_check.py")
ppc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ppc)


# 1 -------------------------------------------------------------------------
@pytest.mark.parametrize("text, expected", [
    ("In _12%_ of pairs", ["12%"]),
    ("r = .41", [".41"]),
    ("a 0.12-point gain", ["0.12"]),
    ("17,008-day", ["17,008"]),
    ("a 7-day mean", []),
    ("14-day", []),
    ("values 3-5", ["3", "5"]),
    ("S5 V5 D13 e0362663", []),
])
def test_coverage_regex_gaps(text, expected):
    assert unkeyed_numbers(text, {}) == expected


# 2 -------------------------------------------------------------------------
def test_check_text_line_offset_and_unkeyed_lines():
    text = "a\n1<!--v:a:d--> b\nunkeyed 49 here"
    base = check_text(text, {"a": 2.0}, {})
    assert "line 2" in base.mismatches[0]          # default offset unchanged
    r = check_text(text, {"a": 2.0}, {}, line_offset=8)
    assert "line 10" in r.mismatches[0]
    assert r.unkeyed == ["49"] and r.unkeyed_lines == [11]
    assert base.unkeyed_lines == [3]


def _fake_root(tmp_path, readme: str) -> Path:
    (tmp_path / "results").symlink_to(_ROOT / "results", target_is_directory=True)
    (tmp_path / "README.md").write_text(readme, encoding="utf-8")
    return tmp_path


def test_check_keyed_readme_reports_readme_line_numbers(tmp_path, monkeypatch):
    readme = ("# T\n\nintro\n\n## Key findings\n\nfirst 49<!--v:S1.players_eligible:d-->\n"
              "stray 50 here and 31%<!--v:S1.players_eligible:.0%-->\n\n## Status\n")
    monkeypatch.setattr(ppc, "ROOT", _fake_root(tmp_path, readme))
    ok, detail = ppc.check_keyed_readme()
    assert not ok
    assert "unkeyed number 50 (README line 8)" in detail
    assert "S1.players_eligible (line 8)" in detail
    assert "key it as NUMBER<!--v:KEY:FORMAT--> or exempt it with <!--v-ignore: reason--> (AGENTS.md rule 15)" in detail


# 3 -------------------------------------------------------------------------
def test_check_keyed_readme_pass_lists_exemptions():
    ok, detail = ppc.check_keyed_readme()
    assert ok
    assert detail.startswith("25 keyed numbers verified, 1 exempt with reason")
    assert "5.3\u20137.5%" in detail and len(detail) > len("25 keyed numbers verified, 1 exempt with reason")


def test_agents_rule_15_forbids_ignore_to_silence_mismatch():
    text = (_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    line = next(l for l in text.splitlines() if l.startswith("15."))
    assert "never be replaced by `v-ignore`" in line


# 4 -------------------------------------------------------------------------
def test_second_49_keyed_to_stress_players():
    readme = (_ROOT / "README.md").read_text(encoding="utf-8")
    assert "(15<!--v:derived.s1.stress.n_low_sd:d--> of 49<!--v:S1.items.stress.players:d-->)" in readme
    assert readme.count("49<!--v:S1.players_eligible:d-->") == 1


# 5 -------------------------------------------------------------------------
def test_stray_backtick_does_not_blank_later_blocks():
    assert unkeyed_numbers("a ` stray 5\n\nlater 7 and `x=3` end", {}) == ["5", "7"]


# 6 -------------------------------------------------------------------------
def test_registry_flatten_collision_raises(tmp_path):
    (tmp_path / "summary.json").write_text('{"a.b": 1, "a": {"b": 2}}')
    with pytest.raises(ValueError, match=r"a\.b"):
        build_registry(tmp_path)


def test_registry_json_key_with_derived_prefix_raises(tmp_path):
    (tmp_path / "summary.json").write_text('{"derived": {"x": 1}}')
    with pytest.raises(ValueError, match=r"derived\.x"):
        build_registry(tmp_path)


# 7 / 8 ---------------------------------------------------------------------
def test_double_hyphen_in_annotation_body_is_error():
    for bad in ["5%<!--v-ignore: a -- b-->", "5%<!--v-ignore: ends with dash--->"]:
        errs = parse_annotations(bad)[2]
        assert any("--" in e for e in errs), bad


def test_spaced_marker_is_error_with_clear_message():
    errs = parse_annotations("x\n31%<!-- v:a:.0%-->")[2]
    assert any("no space after <!--" in e and "line 2" in e for e in errs)
    assert parse_annotations("5%<!-- v-ignore: r-->")[2]
    assert parse_annotations("5%<!-- plain comment -->")[2] == []


# 9 -------------------------------------------------------------------------
def _tmp_results(tmp_path, mutate) -> Path:
    shutil.copytree(_RES, tmp_path / "r", ignore=shutil.ignore_patterns("*.parquet"))
    p = tmp_path / "r" / "tables" / "d13_skill_vs_7day_mean.csv"
    df = pd.read_csv(p)
    mutate(df).to_csv(p, index=False)
    return tmp_path / "r"


def test_missing_scheme_row_raises_keyerror_naming_min_max_key(tmp_path):
    res = _tmp_results(tmp_path, lambda d: d[~((d.scheme == "V3") & (d.method == "M2_hgb"))])
    with pytest.raises(KeyError, match="min_v1_v5"):
        build_registry(res)


def test_extra_v2_row_does_not_widen_range(tmp_path):
    def add_v2(d):
        row = d[(d.scheme == "V1") & (d.method == "M2_hgb")].copy()
        row["scheme"] = "V2"
        row["skill"] = 9.0
        row["mae_gain_points"] = 99.0
        return pd.concat([d, row])
    reg = build_registry(_res := _tmp_results(tmp_path, add_v2))
    assert reg["derived.s4.hgb.skill_vs_7day.max_v1_v5"] == build_registry(_RES)["derived.s4.hgb.skill_vs_7day.max_v1_v5"]
