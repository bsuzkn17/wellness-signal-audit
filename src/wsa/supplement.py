"""D13 supplementary S4 metrics: paired CIs vs the 7-day mean, same-row H1 comparison, integer forecasts.

All inputs are prediction frames from `ladder.run_predictions(..., keep_date=True)`; outputs are
aggregate tables with no player column.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def _mae(y, p) -> float:
    return float(np.mean(np.abs(y - p)))


def _boot_indices(player_arr: np.ndarray, n_boot: int, rng: np.random.Generator) -> list[np.ndarray]:
    """Player-cluster bootstrap: resample players with replacement, pool their rows (copies are separate clusters)."""
    players = pd.unique(player_arr)
    by_player = {p: np.flatnonzero(player_arr == p) for p in players}
    out = []
    for _ in range(n_boot):
        pick = rng.choice(players, size=len(players), replace=True)
        out.append(np.concatenate([by_player[p] for p in pick]))
    return out


def _round_forecast(p) -> np.ndarray:
    """Half-up rounding onto the 1-10 scale."""
    return np.clip(np.floor(np.asarray(p, dtype=float) + 0.5), 1, 10)


def paired_skill(
    preds: pd.DataFrame,
    ref: str = "B3_lag_mean",
    methods: tuple[str, ...] = ("M1_ridge", "M2_hgb"),
    n_boot: int = config.N_BOOTSTRAP,
    seed: int = config.SEED,
) -> pd.DataFrame:
    """Skill of each method vs `ref` (1 - MAE/MAE_ref) with a paired player-cluster bootstrap 95% CI."""
    rng = np.random.default_rng(seed)
    rows = []
    for scheme, g in preds.groupby("scheme", sort=True):
        boot_idx = _boot_indices(g["player"].to_numpy(), n_boot, rng)
        y = g["y"].to_numpy()
        r = g[ref].to_numpy()
        for m in methods:
            if m not in g.columns:
                continue
            p = g[m].to_numpy()
            if np.isnan(p).all():
                continue
            mae_m, mae_r = _mae(y, p), _mae(y, r)
            boot = [1 - _mae(y[i], p[i]) / _mae(y[i], r[i]) for i in boot_idx]
            rows.append(
                {
                    "scheme": scheme,
                    "method": m,
                    "ref": ref,
                    "n_test": int(len(g)),
                    "mae_method": mae_m,
                    "mae_ref": mae_r,
                    "mae_gain_points": mae_r - mae_m,
                    "skill": 1 - mae_m / mae_r,
                    "skill_ci_lo": float(np.percentile(boot, 2.5)),
                    "skill_ci_hi": float(np.percentile(boot, 97.5)),
                }
            )
    return pd.DataFrame(rows)


def same_row_comparison(
    preds: pd.DataFrame,
    base: str = "V1",
    others: tuple[str, ...] = ("V3", "V4", "V5"),
    methods: tuple[str, ...] = ("M1_ridge", "M2_hgb"),
    ref: str = "B3_lag_mean",
    n_boot: int = config.N_BOOTSTRAP,
    seed: int = config.SEED,
) -> pd.DataFrame:
    """MAE change from `base` to each other scheme on the rows (player, date) both schemes predict."""
    keys = ["player", "date"]
    rng = np.random.default_rng(seed)
    b = preds[preds["scheme"] == base].drop_duplicates(keys)
    rows = []
    for other in others:
        o = preds[preds["scheme"] == other].drop_duplicates(keys)
        merged = b.merge(o, on=keys, suffixes=("_b", "_o"))
        if merged.empty:
            continue
        boot_idx = _boot_indices(merged["player"].to_numpy(), n_boot, rng)
        y = merged["y_b"].to_numpy()
        for m in methods:
            if f"{m}_b" not in merged.columns or f"{m}_o" not in merged.columns:
                continue
            pb, po = merged[f"{m}_b"].to_numpy(), merged[f"{m}_o"].to_numpy()
            if np.isnan(pb).all() or np.isnan(po).all():
                continue
            rb, ro = merged[f"{ref}_b"].to_numpy(), merged[f"{ref}_o"].to_numpy()
            mae_b, mae_o = _mae(y, pb), _mae(y, po)
            boot = [_mae(y[i], po[i]) - _mae(y[i], pb[i]) for i in boot_idx]
            rows.append(
                {
                    "base": base,
                    "scheme": other,
                    "method": m,
                    "n_shared": int(len(merged)),
                    "mae_base": mae_b,
                    "mae_other": mae_o,
                    "delta_mae": mae_o - mae_b,
                    "delta_ci_lo": float(np.percentile(boot, 2.5)),
                    "delta_ci_hi": float(np.percentile(boot, 97.5)),
                    "skill_vs_ref_base": 1 - mae_b / _mae(y, rb),
                    "skill_vs_ref_other": 1 - mae_o / _mae(y, ro),
                }
            )
    return pd.DataFrame(rows)


def integer_forecasts(
    preds: pd.DataFrame,
    schemes: tuple[str, ...] = ("V4", "V5"),
    methods: tuple[str, ...] = ("B2_persistence", "B3_lag_mean", "M1_ridge", "M2_hgb"),
) -> pd.DataFrame:
    """Accuracy of forecasts rounded to the integer 1-10 scale (half-up), vs persistence."""
    rows = []
    for scheme in schemes:
        g = preds[preds["scheme"] == scheme]
        if g.empty:
            continue
        y = g["y"].to_numpy()
        pers = g["B2_persistence"].to_numpy()
        pers_r = _round_forecast(pers)
        for m in methods:
            if m not in g.columns:
                continue
            p = g[m].to_numpy()
            if np.isnan(p).all():
                continue
            pr = _round_forecast(p)
            mae, mae_r = _mae(y, p), _mae(y, pr)
            rows.append(
                {
                    "scheme": scheme,
                    "method": m,
                    "mae": mae,
                    "mae_rounded": mae_r,
                    "exact_rate": float(np.mean(pr == y)),
                    "within1_rate": float(np.mean(np.abs(pr - y) <= 1)),
                    "skill_vs_persistence": 1 - mae / _mae(y, pers),
                    "skill_vs_persistence_rounded": 1 - mae_r / _mae(y, pers_r),
                }
            )
    return pd.DataFrame(rows)
