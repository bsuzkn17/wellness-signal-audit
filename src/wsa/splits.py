"""S4: validation schemes of the leakage ladder (analysis_plan.md, table in S4).

Each scheme returns a list of ``Fold`` objects with positional row indices into the feature table.
``check_fold`` states what each scheme guarantees; tests call it on every fold.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import config


@dataclass(frozen=True)
class Fold:
    scheme: str
    name: str
    train: np.ndarray
    test: np.ndarray


def random_rows(df: pd.DataFrame, seed: int = config.SEED, scheme: str = "V1") -> list[Fold]:
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(df))
    cut = int(round(config.TRAIN_FRACTION * len(df)))
    return [Fold(scheme, "random80", np.sort(idx[:cut]), np.sort(idx[cut:]))]


def chronological(df: pd.DataFrame, gap_days: int = config.GAP_DAYS) -> list[Fold]:
    dates = df["date"]
    cutoff = dates.sort_values().iloc[int(round(config.TRAIN_FRACTION * len(df)))]
    train = np.flatnonzero((dates < cutoff - pd.Timedelta(days=gap_days)).to_numpy())
    test = np.flatnonzero((dates >= cutoff).to_numpy())
    return [Fold("V3", f"cutoff_{cutoff.date()}", train, test)]


def rolling_origin(df: pd.DataFrame, gap_days: int = config.GAP_DAYS, min_train_months: int = 6) -> list[Fold]:
    months = df["date"].dt.to_period("M")
    ordered = sorted(months.unique())
    folds = []
    for m in ordered[min_train_months:]:
        start = m.start_time
        train = np.flatnonzero((df["date"] < start - pd.Timedelta(days=gap_days)).to_numpy())
        test = np.flatnonzero((months == m).to_numpy())
        if len(train) and len(test):
            folds.append(Fold("V4", str(m), train, test))
    return folds


def leave_one_player_out(df: pd.DataFrame) -> list[Fold]:
    players = df["player"].to_numpy()
    folds = []
    for k, p in enumerate(pd.unique(players)):
        test = np.flatnonzero(players == p)
        train = np.flatnonzero(players != p)
        folds.append(Fold("V5", f"player_{k:02d}", train, test))  # fold name never carries the ID
    return folds


def leave_one_team_out(df: pd.DataFrame) -> list[Fold]:
    teams = df["team"].to_numpy()
    return [Fold("V6", f"test_{t}", np.flatnonzero(teams != t), np.flatnonzero(teams == t)) for t in pd.unique(teams)]


def all_schemes(df: pd.DataFrame, seed: int = config.SEED) -> dict[str, list[Fold]]:
    return {
        "V1": random_rows(df, seed, "V1"),
        "V2": random_rows(df, seed, "V2"),
        "V3": chronological(df),
        "V4": rolling_origin(df),
        "V5": leave_one_player_out(df),
        "V6": leave_one_team_out(df),
    }


def check_fold(df: pd.DataFrame, fold: Fold, gap_days: int = config.GAP_DAYS) -> None:
    """Raise AssertionError if a fold violates its scheme's guarantee."""
    assert len(np.intersect1d(fold.train, fold.test)) == 0, "train and test overlap"
    if fold.scheme in ("V3", "V4"):
        last_train = df["date"].iloc[fold.train].max()
        first_test = df["date"].iloc[fold.test].min()
        assert (first_test - last_train).days > gap_days, "temporal gap violated"
    if fold.scheme == "V5":
        assert set(df["player"].iloc[fold.train]).isdisjoint(df["player"].iloc[fold.test]), "player in both"
    if fold.scheme == "V6":
        assert set(df["team"].iloc[fold.train]).isdisjoint(df["team"].iloc[fold.test]), "team in both"
