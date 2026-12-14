"""Tests for the additions of deviation D3 (external review, 11 Dec 2026)."""

from __future__ import annotations

from wsa import audit, config, missingness


def test_sd_threshold_only_on_1_to_5_items(grid):
    s = audit.summarize(audit.item_metrics(grid), audit.day_patterns(grid))
    for item, entry in s["items"].items():
        has_thr = any(k.startswith("share_within_sd_lt_") for k in entry)
        assert has_thr == (item in config.SD_THRESHOLD_ITEMS), item
    assert "readiness" not in config.SD_THRESHOLD_ITEMS


def test_normalized_entropy_in_range_and_low_for_straightliners(grid, synth_dir):
    _, info = synth_dir
    m = audit.item_metrics(grid)
    e = m.dropna(subset=["norm_entropy"])
    assert e["norm_entropy"].between(0, 1).all()
    fat = e[e["item"] == "fatigue"].set_index("player")["norm_entropy"]
    planted = fat[fat.index.isin(info["straightliners"])]
    others = fat[~fat.index.isin(info["straightliners"])]
    assert planted.median() < others.median()


def test_glmm_sensitivity_recovers_negative_load_effect(grid, daily_load):
    res = missingness.fit_glmm(missingness.build_table(grid, daily_load))
    assert res["coef_load_within"] < 0
    assert res["approx_ci95"][1] < 0
