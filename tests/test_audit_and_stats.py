"""Known-answer tests: the analysis must recover what synth.py planted."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from wsa import audit, decompose, missingness
from wsa.privacy import ID_PATTERN


def test_active_grid_is_contiguous(grid):
    steps = grid.groupby("player")["date"].diff().dt.days.dropna()
    assert steps.eq(1).all()
    assert grid["reported"].dtype == bool


def test_planted_straightliners_are_flagged(grid, synth_dir):
    _, info = synth_dir
    patterns = audit.day_patterns(grid)
    flagged = set(patterns.loc[patterns["straight_share"] > 0.5, "player"])
    planted = set(info["straightliners"])
    assert planted <= flagged
    assert len(flagged - planted) <= 1


def test_item_metrics_ranges(grid):
    m = audit.item_metrics(grid)
    assert m["coverage"].between(0, 1).all()
    assert (m.dropna(subset=["scale_used"])["scale_used"] <= 1).all()
    assert m["out_of_range"].fillna(0).sum() == 0


def test_summary_has_no_player_ids(grid):
    s = audit.summarize(audit.item_metrics(grid), audit.day_patterns(grid))
    assert "Team" not in str({k: v for k, v in s.items() if k != "items"})
    assert not ID_PATTERN.search(json.dumps(s, default=str))
    assert s["players_eligible"] <= s["players_total"]


def test_missingness_recovers_planted_negative_load_effect(grid, daily_load):
    table = missingness.build_table(grid, daily_load)
    res = missingness.fit(table)
    lo, hi = res["ci95"]
    assert res["coef_log_load_prev"] < 0
    assert hi < 0  # planted beta = -0.35


def test_icc_known_answer():
    rng = np.random.default_rng(1)
    rows = []
    for p in range(200):
        mu = rng.normal(0, 1.0)  # between variance 1
        for _ in range(50):
            rows.append({"player": f"p{p}", "x": mu + rng.normal(0, 1.0)})  # within variance 1
    icc = decompose.icc1(pd.DataFrame(rows), "x")
    assert abs(icc - 0.5) < 0.07


def test_icc_positive_on_synthetic(grid):
    t = decompose.icc_table(grid)
    assert (t["icc1"] > 0).all()


def test_two_level_correlations_and_mixed_model(grid):
    corr = decompose.two_level_correlations(grid)
    assert len(corr) == 21
    assert corr[["r_between", "r_within"]].abs().le(1).all().all()
    mm = decompose.mixed_model(grid)
    assert mm["beta_within"] > 0  # fatigue and readiness share the planted latent state
