"""S5 (deviation D7): does measurement quality change how good a readiness forecast looks?

Players are split into equal tertiles by their mean normalized entropy over the five 1-5 items
(computed from S1). The grouping never uses the target and is never a model input; it only splits
the S4 test rows for reporting.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import audit, config

GROUPS = ("low", "mid", "high")
SCHEMES = ("V4", "V5")
METHODS = ("B2_persistence", "B3_lag_mean", "M1_ridge", "M2_hgb")


def entropy_groups(grid: pd.DataFrame) -> pd.DataFrame:
    """player -> mean normalized entropy over the 1-5 items -> tertile label (low/mid/high)."""
    metrics = audit.item_metrics(grid)
    counts = metrics.groupby("player")["n_reports"].max()
    eligible = counts[counts >= config.MIN_REPORTS_PER_PLAYER].index
    m = metrics[metrics["player"].isin(eligible) & metrics["item"].isin(config.SD_THRESHOLD_ITEMS)]
    mean_entropy = m.groupby("player")["norm_entropy"].mean().dropna()
    ordered = mean_entropy.reset_index().sort_values(["norm_entropy", "player"]).reset_index(drop=True)
    ordered["group"] = [GROUPS[min(i * 3 // len(ordered), 2)] for i in range(len(ordered))]
    return ordered.rename(columns={"norm_entropy": "mean_entropy"})


def readiness_variability(grid: pd.DataFrame, groups: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Exploratory (not part of D7): how the entropy groups relate to the variability of readiness itself.

    Returns the median within-player readiness SD per group (ID-free) and the Spearman correlation between
    players' mean entropy and their readiness SD.
    """
    metrics = audit.item_metrics(grid)
    sd = metrics[metrics["item"] == config.TARGET].set_index("player")["within_sd"]
    joined = groups.set_index("player").join(sd.rename("readiness_sd"))
    table = (joined.groupby("group")["readiness_sd"].median().reindex(GROUPS).round(2)
             .rename("median_readiness_sd").reset_index())
    rho = float(joined["mean_entropy"].corr(joined["readiness_sd"], method="spearman"))
    return table, rho


def _mae(y, p) -> float:
    return float(np.mean(np.abs(y - p)))


def stratified_metrics(preds: pd.DataFrame, groups: pd.DataFrame, n_boot: int = config.N_BOOTSTRAP,
                       seed: int = config.SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per group x scheme metrics and the primary low-vs-high contrast. Output tables carry no player IDs."""
    rng = np.random.default_rng(seed)
    data = preds[preds["scheme"].isin(SCHEMES)].merge(groups[["player", "group"]], on="player", how="inner")
    rows, contrasts = [], []
    for scheme, gs in data.groupby("scheme", sort=True):
        boot_skill: dict[str, np.ndarray] = {}
        for group in GROUPS:
            g = gs[gs["group"] == group]
            if g.empty:
                continue
            player_arr = g["player"].to_numpy()
            players = pd.unique(player_arr)
            index = {p: np.flatnonzero(player_arr == p) for p in players}
            y = g["y"].to_numpy()
            pred = {m: g[m].to_numpy() for m in METHODS}
            row = {"scheme": scheme, "group": group, "n_players": int(len(players)), "n_test": int(len(g))}
            for m in METHODS:
                row[f"mae_{m}"] = _mae(y, pred[m])
            draws = {k: [] for k in ("M1_vs_B2", "M1_vs_B3", "M2_vs_B2", "M2_vs_B3")}
            for _ in range(n_boot):
                idx = np.concatenate([index[p] for p in rng.choice(players, size=len(players), replace=True)])
                for model in ("M1", "M2"):
                    mcol = "M1_ridge" if model == "M1" else "M2_hgb"
                    for base, bcol in (("B2", "B2_persistence"), ("B3", "B3_lag_mean")):
                        draws[f"{model}_vs_{base}"].append(1 - _mae(y[idx], pred[mcol][idx]) / _mae(y[idx], pred[bcol][idx]))
            for model in ("M1", "M2"):
                mcol = "M1_ridge" if model == "M1" else "M2_hgb"
                for base, bcol in (("B2", "B2_persistence"), ("B3", "B3_lag_mean")):
                    key = f"{model}_vs_{base}"
                    row[f"skill_{key}"] = 1 - _mae(y, pred[mcol]) / _mae(y, pred[bcol])
                    row[f"skill_{key}_lo"] = float(np.percentile(draws[key], 2.5))
                    row[f"skill_{key}_hi"] = float(np.percentile(draws[key], 97.5))
            boot_skill[group] = np.array(draws["M2_vs_B3"])
            rows.append(row)
        if "low" in boot_skill and "high" in boot_skill:
            point = {r["group"]: r["skill_M2_vs_B3"] for r in rows if r["scheme"] == scheme}
            diff = boot_skill["low"] - boot_skill["high"]
            contrasts.append({
                "scheme": scheme,
                "skill_M2_vs_B3_low_minus_high": point["low"] - point["high"],
                "ci_lo": float(np.percentile(diff, 2.5)),
                "ci_hi": float(np.percentile(diff, 97.5)),
            })
    return pd.DataFrame(rows), pd.DataFrame(contrasts)


def group_summary(groups: pd.DataFrame) -> pd.DataFrame:
    """ID-free description of the tertiles."""
    summary = groups.groupby("group")["mean_entropy"].agg(["size", "min", "median", "max"]).reindex(GROUPS).reset_index()
    return summary.round({"min": 2, "median": 2, "max": 2})
