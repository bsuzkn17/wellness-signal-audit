"""B6: the 'both schemes' S5 contrast must format identically under its V4 and V5 keys."""

import importlib.util
import re
import shutil
from pathlib import Path

import pandas as pd

from wsa.registry import build_registry

_ROOT = Path(__file__).resolve().parents[1]
RES = _ROOT / "results" / "real"
_spec = importlib.util.spec_from_file_location("prepublish_check_pairs", _ROOT / "scripts" / "prepublish_check.py")
ppc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ppc)

V4 = "derived.s5.v4.hgb.contrast_low_minus_high"
V5 = "derived.s5.v5.hgb.contrast_low_minus_high"
SUFFIX = (" (the two values now differ: key both numbers separately and remove the pair "
          "from RESULTS_SAME_VALUE_PAIRS in scripts/prepublish_check.py)")
MISSING_SUFFIX = " (a key was renamed or a result is missing: re-run the analysis to restore the result, or update the key names in RESULTS_SAME_VALUE_PAIRS in scripts/prepublish_check.py)"


def test_same_value_pair_ok_on_real_registry():
    assert ppc.same_value_pair_problems(build_registry(RES), ppc.RESULTS_SAME_VALUE_PAIRS) == []


def test_same_value_pair_detects_divergence():
    reg = dict(build_registry(RES))
    reg[V5] = 0.123
    problems = ppc.same_value_pair_problems(reg, ppc.RESULTS_SAME_VALUE_PAIRS)
    assert len(problems) == 1
    assert V4 in problems[0] and V5 in problems[0] and "'0.123'" in problems[0]
    assert problems[0].endswith(SUFFIX)


def test_same_value_pair_missing_key_fails():
    reg = dict(build_registry(RES))
    del reg[V5]
    problems = ppc.same_value_pair_problems(reg, ppc.RESULTS_SAME_VALUE_PAIRS)
    assert problems == [f"same-value pair: {V5} missing from registry{MISSING_SUFFIX}"]
    assert "now differ" not in problems[0]
    assert "remove the pair" not in problems[0]


def test_pair_suffixes_contain_no_semicolon():
    assert ";" not in ppc.PAIR_FIX_SUFFIX
    assert ";" not in ppc.PAIR_MISSING_SUFFIX
    assert ppc.PAIR_FIX_SUFFIX == SUFFIX
    assert ppc.PAIR_MISSING_SUFFIX == MISSING_SUFFIX


def test_same_value_pair_label_is_number_free():
    label = ppc.RESULTS_SAME_VALUE_PAIRS[0][3]
    assert not re.search(r"\d\.\d", label)
    assert "0.070" not in label
    assert "\u2212" not in label


def _diverged_root(tmp_path):
    (tmp_path / "docs").mkdir()
    shutil.copy(_ROOT / "docs" / "results.md", tmp_path / "docs" / "results.md")
    shutil.copytree(RES, tmp_path / "results" / "real")
    csv = tmp_path / "results" / "real" / "tables" / "s5_contrast.csv"
    df = pd.read_csv(csv)
    df.loc[df["scheme"] == "V5", "skill_M2_vs_B3_low_minus_high"] = 0.123
    df.to_csv(csv, index=False)


def test_check_keyed_results_fails_on_pair_divergence(tmp_path, monkeypatch):
    _diverged_root(tmp_path)
    monkeypatch.setattr(ppc, "ROOT", tmp_path)
    ok, detail = ppc.check_keyed_results()
    assert ok is False
    assert V5 in detail
    assert "same-value pair" in detail
    assert "AGENTS.md rule 15" not in detail


def test_pair_problem_comes_before_the_hint(tmp_path, monkeypatch):
    _diverged_root(tmp_path)
    text = (tmp_path / "docs" / "results.md").read_text(encoding="utf-8")
    (tmp_path / "docs" / "results.md").write_text(text.replace("## 0. Key findings\n", "## 0. Key findings\n\nUnkeyed 12.34 here.\n", 1), encoding="utf-8")
    monkeypatch.setattr(ppc, "ROOT", tmp_path)
    ok, detail = ppc.check_keyed_results()
    assert ok is False
    assert "unkeyed number 12.34" in detail
    assert detail.index("same-value pair") < detail.index("(AGENTS.md rule 15)")
    assert detail.rstrip().endswith("(AGENTS.md rule 15)")
