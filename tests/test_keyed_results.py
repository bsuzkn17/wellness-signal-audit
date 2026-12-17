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
