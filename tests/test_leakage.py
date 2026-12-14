"""Leakage guards. Owner-only file (AGENTS.md rule 11): do not edit to make code pass."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from wsa import config, features, ladder, models, splits


@pytest.fixture(scope="module")
def table(grid, daily_load):
    return features.build(grid, daily_load)


def _tiny_grid():
    dates = pd.date_range("2021-01-01", periods=10, freq="D")
    frame = pd.DataFrame({"player": "TeamA-0000aaaa", "team": "TeamA", "date": dates})
    for item in config.WELLNESS_ITEMS:
        frame[item] = np.nan
    frame["readiness"] = [5, np.nan, 7, 8, np.nan, np.nan, 6, 4, 3, 2]
    frame["fatigue"] = 3
    frame["reported"] = frame["readiness"].notna()
    return frame


def test_lags_are_past_only():
    out = features.build(_tiny_grid())
    row = out[out["date"] == pd.Timestamp("2021-01-07")].iloc[0]  # readiness 6
    assert row["readiness_lag1"] != row["readiness_lag1"]  # day 6 missing -> NaN
    assert row["readiness_lag3"] == 8
    assert row["readiness_last"] == 8 and row["days_since_last"] == 3
    assert row["y"] == 6


def test_non_contiguous_grid_is_rejected():
    g = _tiny_grid().drop(index=4)
    with pytest.raises(ValueError):
        features.build(g)


def test_every_fold_respects_its_scheme(table):
    for scheme, folds in splits.all_schemes(table).items():
        assert folds, scheme
        for fold in folds:
            splits.check_fold(table, fold)


def test_random_split_mixes_players_and_days(table):
    fold = splits.random_rows(table)[0]
    shared = set(table["player"].iloc[fold.train]) & set(table["player"].iloc[fold.test])
    assert len(shared) > 0  # the point of V1: the same players and neighbouring days on both sides


def test_fold_names_carry_no_player_id(table):
    for folds in splits.all_schemes(table).values():
        for fold in folds:
            assert "Team" not in fold.name or fold.name.startswith("test_Team")


def test_baselines_do_not_read_test_targets(table):
    fold = splits.chronological(table)[0]
    train, test = table.iloc[fold.train], table.iloc[fold.test].copy()
    before = models.baselines(train, test)
    test["y"] = 99.0
    after = models.baselines(train, test)
    for key in before:
        np.testing.assert_array_equal(before[key], after[key])


def test_train_only_encoding_ignores_test_targets_but_leaky_one_does_not(table):
    fold = splits.random_rows(table)[0]
    train, test = table.iloc[fold.train], table.iloc[fold.test].copy()
    cols = features.feature_columns()
    clean = models.fit_predict_target_encoding(train, test, cols, leaky=False)
    leaky = models.fit_predict_target_encoding(train, test, cols, leaky=True)
    test2 = test.assign(y=10.0)
    np.testing.assert_allclose(clean, models.fit_predict_target_encoding(train, test2, cols, leaky=False))
    assert not np.allclose(leaky, models.fit_predict_target_encoding(train, test2, cols, leaky=True))


def test_shuffled_target_gives_no_skill(table):
    """Global permutation null (analysis_plan.md, deviation D1)."""
    res = ladder.shuffled_target_check(table)
    assert (res["skill_ridge_vs_global_mean"] < 0.02).all(), res
    v1 = res.set_index("scheme").loc["V1"]
    # positive control: test labels inside a feature must show up as "skill" on a null target
    assert v1["control_skill_encoding_allrows"] > v1["control_skill_encoding_trainonly"], res
