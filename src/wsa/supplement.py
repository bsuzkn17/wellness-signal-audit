"""D13 supplementary analyses (exploratory; deviation D13 in analysis_plan.md).

Seven analyses, each returning an aggregate table with no player column:

S4 (inputs: prediction frames from `ladder.run_predictions(..., keep_date=True)`)
- `paired_skill`: skill of ridge and gradient boosting over the 7-day mean, with paired
  player-cluster bootstrap 95% CIs.
- `same_row_comparison`: MAE change from V1 to another scheme on the rows both predict (H1).
- `integer_forecasts`: forecasts rounded to the integer 1-10 scale; MAE, exact and +-1 hit rates.

S5 (inputs: S4 prediction frames and the S5 entropy groups)
- `s5_influence`: leave-one-player-out influence on gradient boosting's skill over the 7-day
  mean in the low and high groups, and the skill without the k most influential players.

S3 and S1 (inputs: the daily wellness grid; the CLI passes only eligible players to the first two)
- `mixed_models_all`: within-player slope of readiness on every other item, random intercept
  and random intercept + slope.
- `icc_bootstrap`: ICC(1) per item with player-cluster bootstrap 95% CIs.
- `no_exclusion_sensitivity`: low-within-SD share and ICC(1) for eligible players vs all players
  (the pre-specified "no exclusion" sensitivity).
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


def s5_influence(
    preds: pd.DataFrame,
    groups: pd.DataFrame,
    schemes: tuple[str, ...] = ("V4", "V5"),
    model: str = "M2_hgb",
    ref: str = "B3_lag_mean",
    k: int = 2,
) -> pd.DataFrame:
    """Leave-one-player-out influence on the pooled skill of `model` vs `ref` within the low/high entropy groups."""
    rows = []
    for scheme in schemes:
        g_s = preds[preds["scheme"] == scheme]
        if g_s.empty or model not in g_s.columns or g_s[model].isna().all():
            continue
        for grp in ("low", "high"):
            members = groups.loc[groups["group"] == grp, "player"]
            g = g_s[g_s["player"].isin(members)]
            if g.empty:
                continue
            e_m = (g["y"] - g[model]).abs().groupby(g["player"]).sum()
            e_r = (g["y"] - g[ref]).abs().groupby(g["player"]).sum()
            tot_m, tot_r = e_m.sum(), e_r.sum()
            n = len(e_m)
            loo = 1 - (tot_m - e_m) / (tot_r - e_r) if n >= 2 else pd.Series(dtype=float)
            top = loo.sort_values(ascending=False).index[:k]
            rest_r = tot_r - e_r[top].sum()
            without = 1 - (tot_m - e_m[top].sum()) / rest_r if n > k and rest_r > 0 else np.nan
            rows.append(
                {
                    "scheme": scheme,
                    "group": grp,
                    "n_players": int(n),
                    "skill_full": float(1 - tot_m / tot_r),
                    "jackknife_min": float(loo.min()) if n >= 2 else np.nan,
                    "jackknife_max": float(loo.max()) if n >= 2 else np.nan,
                    "skill_without_top_k": float(without),
                    "k": int(k),
                }
            )
    return pd.DataFrame(rows)


def _mixed_fit(d: pd.DataFrame, outcome: str, re_formula: str | None):
    import warnings

    import statsmodels.formula.api as smf

    kw = {"re_formula": re_formula} if re_formula else {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return smf.mixedlm(f"{outcome} ~ within + between", d, groups=d["player"], **kw).fit(reml=True)


def mixed_models_all(data: pd.DataFrame, outcome: str = "readiness") -> pd.DataFrame:
    """Within-player slope of `outcome` on every other wellness item: random intercept and random intercept + slope.

    The random-intercept model is the pre-specified one (as in `decompose.mixed_model`); if it fails, the error is
    raised. Only the supplementary random-slope fit falls back to NaN when it cannot be estimated.
    """
    rows = []
    for predictor in config.WELLNESS_ITEMS:
        if predictor == outcome:
            continue
        d = data[["player", outcome, predictor]].dropna().copy()
        d["between"] = d.groupby("player")[predictor].transform("mean")
        d["within"] = d[predictor] - d["between"]
        row = {"predictor": predictor, "n_obs": int(len(d)), "n_players": int(d["player"].nunique())}
        # Pre-specified random-intercept model: a failure must surface, not become NaN.
        res = _mixed_fit(d, outcome, None)
        ci = res.conf_int()
        row.update(beta_within=float(res.params["within"]), ci_lo=float(ci.loc["within", 0]), ci_hi=float(ci.loc["within", 1]))
        try:
            res = _mixed_fit(d, outcome, "~within")
            ci = res.conf_int()
            row.update(
                beta_within_rs=float(res.params["within"]),
                ci_lo_rs=float(ci.loc["within", 0]),
                ci_hi_rs=float(ci.loc["within", 1]),
                slope_sd_rs=float(np.sqrt(res.cov_re.loc["within", "within"])),
            )
        except Exception:
            row.update(beta_within_rs=np.nan, ci_lo_rs=np.nan, ci_hi_rs=np.nan, slope_sd_rs=np.nan)
        rows.append(row)
    cols = ["predictor", "n_obs", "n_players", "beta_within", "ci_lo", "ci_hi",
            "beta_within_rs", "ci_lo_rs", "ci_hi_rs", "slope_sd_rs"]
    return pd.DataFrame(rows)[cols]


def icc_bootstrap(data: pd.DataFrame, n_boot: int = config.N_BOOTSTRAP, seed: int = config.SEED) -> pd.DataFrame:
    """ICC(1) per wellness item with a player-cluster bootstrap 95% CI (each drawn copy is its own cluster)."""
    from .decompose import icc1

    rng = np.random.default_rng(seed)
    items = list(config.WELLNESS_ITEMS)
    d = data[["player", *items]]
    by_player = {p: g for p, g in d.groupby("player", sort=True)}
    players = np.array(list(by_player))
    boots = {i: [] for i in items}
    for b in range(n_boot):
        pick = rng.choice(players, size=len(players), replace=True)
        parts = []
        for j, p in enumerate(pick):
            part = by_player[p].copy()
            part["player"] = f"{b}_{j}"
            parts.append(part)
        sample = pd.concat(parts, ignore_index=True)
        for i in items:
            boots[i].append(icc1(sample, i))
    rows = []
    for i in items:
        arr = np.asarray(boots[i], dtype=float)
        arr = arr[np.isfinite(arr)]
        rows.append(
            {
                "item": i,
                "icc1": icc1(data, i),
                "ci_lo": float(np.percentile(arr, 2.5)) if len(arr) else np.nan,
                "ci_hi": float(np.percentile(arr, 97.5)) if len(arr) else np.nan,
            }
        )
    return pd.DataFrame(rows)


def no_exclusion_sensitivity(grid: pd.DataFrame, min_reports: int = config.MIN_REPORTS_PER_PLAYER) -> pd.DataFrame:
    """Low-within-SD share and ICC(1) per item for eligible players vs all players (no 30-report exclusion).

    `n_players_eligible` / `n_players_all` count players in each set (the same for every item). The low-SD share
    is computed over players with at least 2 reports on that item (`audit.summarize` keeps players with fewer
    reports in the denominator; for the eligible set the two agree unless an eligible player has <2 reports on an
    item). ICC(1) uses every player with at least one report on the item.
    """
    from . import audit
    from .decompose import icc1

    metrics = audit.item_metrics(grid)
    counts = metrics.groupby("player")["n_reports"].max()
    eligible = set(counts[counts >= min_reports].index)
    grid_el = grid[grid["player"].isin(eligible)]
    rows = []
    for item in config.WELLNESS_ITEMS:
        m = metrics[metrics["item"] == item]
        row = {
            "item": item,
            "n_players_eligible": int(m["player"].isin(eligible).sum()),
            "n_players_all": int(len(m)),
        }
        for tag, sub in (("eligible", m[m["player"].isin(eligible)]), ("all", m)):
            if item in config.SD_THRESHOLD_ITEMS:
                sd = sub.loc[sub["n_reports"] >= 2, "within_sd"].dropna()
                row[f"share_low_sd_{tag}"] = float((sd < config.LOW_WITHIN_SD).mean()) if len(sd) else np.nan
            else:
                row[f"share_low_sd_{tag}"] = np.nan
        row["icc_eligible"] = icc1(grid_el, item)
        row["icc_all"] = icc1(grid, item)
        rows.append(row)
    cols = ["item", "n_players_eligible", "n_players_all", "share_low_sd_eligible", "share_low_sd_all", "icc_eligible", "icc_all"]
    return pd.DataFrame(rows)[cols]
