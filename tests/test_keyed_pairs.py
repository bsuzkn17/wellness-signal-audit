"""B6: the 'both schemes' S5 contrast must format identically under its V4 and V5 keys."""

import importlib.util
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


def test_same_value_pair_ok_on_real_registry():
    assert ppc.same_value_pair_problems(build_registry(RES), ppc.RESULTS_SAME_VALUE_PAIRS) == []


def test_same_value_pair_detects_divergence():
    reg = dict(build_registry(RES))
    reg[V5] = 0.123
    problems = ppc.same_value_pair_problems(reg, ppc.RESULTS_SAME_VALUE_PAIRS)
    assert len(problems) == 1
    assert V4 in problems[0] and V5 in problems[0] and "'0.123'" in problems[0]


def test_same_value_pair_missing_key_fails():
    reg = dict(build_registry(RES))
    del reg[V5]
    assert ppc.same_value_pair_problems(reg, ppc.RESULTS_SAME_VALUE_PAIRS) == [
        f"same-value pair: {V5} missing from registry"]


def test_check_keyed_results_fails_on_pair_divergence(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    shutil.copy(_ROOT / "docs" / "results.md", tmp_path / "docs" / "results.md")
    shutil.copytree(RES, tmp_path / "results" / "real")
    csv = tmp_path / "results" / "real" / "tables" / "s5_contrast.csv"
    df = pd.read_csv(csv)
    df.loc[df["scheme"] == "V5", "skill_M2_vs_B3_low_minus_high"] = 0.123
    df.to_csv(csv, index=False)
    monkeypatch.setattr(ppc, "ROOT", tmp_path)
    ok, detail = ppc.check_keyed_results()
    assert ok is False
    assert V5 in detail
