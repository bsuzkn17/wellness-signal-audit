"""S4: modelling table for next-day readiness.

All features describe the PAST relative to the target day (lags), so building them on the full
table is not leakage. Anything that is *learned* (player means, imputation, scaling) happens
inside a training fold (see models.py).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

OTHER_ITEMS = tuple(i for i in config.WELLNESS_ITEMS if i != config.TARGET)


def build(grid: pd.DataFrame, daily_load: pd.DataFrame | None = None, n_lags: int = config.N_LAGS) -> pd.DataFrame:
    g = grid.sort_values(["player", "date"]).copy()
    if daily_load is not None:
        g = g.merge(daily_load[["player", "date", "daily_load"]], on=["player", "date"], how="left")
    else:
        g["daily_load"] = np.nan
    # the active grid is one row per calendar day per player; assert it so shifts mean "days"
    step = g.groupby("player")["date"].diff().dt.days.dropna()
    if not step.eq(1).all():
        raise ValueError("features.build expects one contiguous daily row per player")

    by = g.groupby("player", sort=False)
    target = config.TARGET
    lag_cols = []
    for k in range(1, n_lags + 1):
        col = f"{target}_lag{k}"
        g[col] = by[target].shift(k)
        lag_cols.append(col)
    for item in OTHER_ITEMS:
        g[f"{item}_lag1"] = by[item].shift(1)
    g["log_load_lag1"] = np.log1p(by["daily_load"].shift(1))

    lags = g[lag_cols].to_numpy()
    has = ~np.isnan(lags)
    first = np.where(has.any(axis=1), has.argmax(axis=1), -1)
    g["readiness_last"] = np.where(first >= 0, lags[np.arange(len(g)), np.clip(first, 0, None)], np.nan)
    g["days_since_last"] = np.where(first >= 0, first + 1, np.nan)
    counts = has.sum(axis=1)
    sums = np.where(has, lags, 0.0).sum(axis=1)
    g["readiness_lagmean"] = np.where(counts > 0, sums / np.maximum(counts, 1), np.nan)

    out = g.loc[g[target].notna()].reset_index(drop=True)
    out["y"] = out[target].astype(float)
    return out


def feature_columns(n_lags: int = config.N_LAGS) -> list[str]:
    return (
        [f"{config.TARGET}_lag{k}" for k in range(1, n_lags + 1)]
        + [f"{i}_lag1" for i in OTHER_ITEMS]
        + ["log_load_lag1", "days_since_last"]
    )
