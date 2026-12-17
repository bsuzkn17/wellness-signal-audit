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
