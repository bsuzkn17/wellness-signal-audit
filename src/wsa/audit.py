"""S1: measurement quality of the wellness self-reports (descriptive only)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def active_grid(wellness: pd.DataFrame) -> pd.DataFrame:
    """Restrict each player to their active window (first to last day with any wellness answer)."""
    answered = wellness[list(config.WELLNESS_ITEMS)].notna().any(axis=1)
    bounds = wellness.loc[answered].groupby("player")["date"].agg(["min", "max"])
    merged = wellness.merge(bounds, left_on="player", right_index=True)
    in_window = (merged["date"] >= merged["min"]) & (merged["date"] <= merged["max"])
    out = merged.loc[in_window].drop(columns=["min", "max"]).copy()
    out["reported"] = out[list(config.WELLNESS_ITEMS)].notna().any(axis=1)
    return out.reset_index(drop=True)


def _longest_run(values: pd.Series) -> int:
    """Longest run of consecutive calendar days with the same answer; a missing day (NaN) ends a run."""
    best = run = 0
    prev = None
    for v in values.to_numpy():
        if pd.isna(v):
            run, prev = 0, None
            continue
        run = run + 1 if prev is not None and v == prev else 1
        best = max(best, run)
        prev = v
    return int(best)


def item_metrics(grid: pd.DataFrame) -> pd.DataFrame:
    """One row per player x item. Player IDs are kept here but must never reach a published output."""
    rows = []
    for (player, team), g in grid.groupby(["player", "team"], sort=False):
        n_days = len(g)
        for item in config.WELLNESS_ITEMS:
            s = g[item].dropna()
            scale = config.ITEM_SCALES[item]
            n = len(s)
            row = {
                "player": player,
                "team": team,
                "item": item,
                "n_reports": n,
                "coverage": n / n_days if n_days else np.nan,
                "within_sd": float(s.std(ddof=1)) if n > 1 else np.nan,
                "mode_share": float(s.value_counts(normalize=True).iloc[0]) if n else np.nan,
                "longest_run": _longest_run(g[item]) if scale is not None else np.nan,
            }
            if scale is not None and n:
                n_levels = int(scale[1] - scale[0] + 1)
                probs = s.value_counts(normalize=True).to_numpy()
                row["norm_entropy"] = float(-(probs * np.log(probs)).sum() / np.log(n_levels)) if n_levels > 1 else np.nan
                row["scale_used"] = s.nunique() / n_levels
                row["extreme_share"] = float(((s == scale[0]) | (s == scale[1])).mean())
                row["out_of_range"] = int(((s < scale[0]) | (s > scale[1])).sum())
                row["non_integer"] = int((s % 1 != 0).sum())
            rows.append(row)
    return pd.DataFrame(rows)


def day_patterns(grid: pd.DataFrame) -> pd.DataFrame:
    """Per player: share of reported days that are straight-lined, and share copied from the previous day."""
    items = list(config.LIKERT_1_5)
    rows = []
    for (player, team), g in grid.groupby(["player", "team"], sort=False):
        g = g.sort_values("date")
        complete = g[items].notna().all(axis=1)
        sub = g.loc[complete, items]
        straight = sub.nunique(axis=1).eq(1)
        prev = g[items].shift(1)
        prev_day_ok = g["date"].diff().dt.days.eq(1) & complete & prev.notna().all(axis=1)
        copied = (g[items] == prev).all(axis=1) & prev_day_ok
        rows.append(
            {
                "player": player,
                "team": team,
                "complete_days": int(complete.sum()),
                "straight_share": float(straight.mean()) if len(sub) else np.nan,
                "copy_share": float(copied.sum() / prev_day_ok.sum()) if prev_day_ok.sum() else np.nan,
            }
        )
    return pd.DataFrame(rows)


def summarize(metrics: pd.DataFrame, patterns: pd.DataFrame, min_reports: int = config.MIN_REPORTS_PER_PLAYER) -> dict:
    """Aggregate, ID-free summary used for reporting."""
    eligible = metrics.groupby("player")["n_reports"].max() >= min_reports
    keep = set(eligible[eligible].index)
    m = metrics[metrics["player"].isin(keep)]
    p = patterns[patterns["player"].isin(keep)]
    by_item = {}
    for item, g in m.groupby("item"):
        entry = {
            "players": int(g["player"].nunique()),
            "median_coverage": float(g["coverage"].median()),
            "median_within_sd": float(g["within_sd"].median()),
            "median_mode_share": float(g["mode_share"].median()),
        }
        if item in config.SD_THRESHOLD_ITEMS:
            for thr in (config.LOW_WITHIN_SD, *config.LOW_WITHIN_SD_SENSITIVITY):
                entry[f"share_within_sd_lt_{thr}"] = float((g["within_sd"] < thr).mean())
        if "norm_entropy" in g:
            entry["median_norm_entropy"] = float(g["norm_entropy"].median())
        if "scale_used" in g:
            entry["median_scale_used"] = float(g["scale_used"].median())
            entry["out_of_range_total"] = int(g["out_of_range"].fillna(0).sum())
            entry["non_integer_total"] = int(g["non_integer"].fillna(0).sum())
            entry["median_longest_run"] = float(g["longest_run"].median())
        by_item[item] = entry
    return {
        "players_total": int(metrics["player"].nunique()),
        "players_eligible": len(keep),
        "min_reports": min_reports,
        "items": by_item,
        "median_straight_share": float(p["straight_share"].median()),
        "players_straight_over_50pct": int((p["straight_share"] > 0.5).sum()),
        "median_copy_share": float(p["copy_share"].median()),
        "players_copy_over_50pct": int((p["copy_share"] > 0.5).sum()),
    }
