"""S2: is not-reporting related to the previous day's load?

Model (analysis_plan.md, S2): logit P(reported) ~ log1p(load_{t-1}) + weekday + player fixed effects,
standard errors clustered by player. "No load recorded" is kept separate from "zero load".
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm


def build_table(grid: pd.DataFrame, daily_load: pd.DataFrame) -> pd.DataFrame:
    table = grid[["player", "team", "date", "reported"]].merge(
        daily_load[["player", "date", "daily_load"]], on=["player", "date"], how="left"
    )
    table = table.sort_values(["player", "date"])
    prev = table.groupby("player")["daily_load"].shift(1)
    prev_day = table.groupby("player")["date"].shift(1)
    contiguous = (table["date"] - prev_day).dt.days.eq(1)
    table["load_prev_known"] = (prev.notna() & contiguous).astype(int)
    table["log_load_prev"] = np.where(table["load_prev_known"] == 1, np.log1p(prev.fillna(0)), 0.0)
    table["weekday"] = table["date"].dt.day_of_week
    return table.dropna(subset=["reported"]).reset_index(drop=True)


def fit(table: pd.DataFrame) -> dict:
    """Return the load coefficient with a cluster-robust 95% interval (no player IDs in the result)."""
    data = table.copy()
    data["reported"] = data["reported"].astype(int)
    # players who always or never report carry no information under fixed effects
    varying = data.groupby("player")["reported"].transform(lambda s: s.nunique() > 1)
    data = data[varying]
    X = pd.concat(
        [
            data[["log_load_prev", "load_prev_known"]],
            pd.get_dummies(data["weekday"], prefix="wd", drop_first=True, dtype=float),
            pd.get_dummies(data["player"], prefix="p", drop_first=True, dtype=float),
        ],
        axis=1,
    )
    X = sm.add_constant(X, has_constant="add").astype(float)
    groups = pd.factorize(data["player"])[0]
    model = sm.GLM(data["reported"].astype(float), X, family=sm.families.Binomial())
    res = model.fit(cov_type="cluster", cov_kwds={"groups": groups})
    coef = float(res.params["log_load_prev"])
    lo, hi = (float(x) for x in res.conf_int().loc["log_load_prev"])
    return {
        "n_player_days": int(len(data)),
        "n_players": int(data["player"].nunique()),
        "report_rate": float(data["reported"].mean()),
        "coef_log_load_prev": coef,
        "ci95": [lo, hi],
        "odds_ratio_per_unit": float(np.exp(coef)),
        "p_value": float(res.pvalues["log_load_prev"]),
    }


def fit_glmm(table: pd.DataFrame, seed: int = 0) -> dict:
    """Sensitivity model (deviation D3): random-intercept logistic regression with a Mundlak term.

    logit P(reported) ~ load_within + load_player_mean + load_prev_known + weekday + (1 | player)

    Unlike the fixed-effects model, players who always (or never) report stay in the sample. The
    player mean of the load (Mundlak 1978) separates the between-player association, so the
    within-player coefficient keeps the same meaning as in the primary model. Fitted with statsmodels'
    variational Bayes GLMM; the result is an approximate posterior mean and SD.
    """
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

    data = table.copy()
    data["reported"] = data["reported"].astype(int)
    known = data["load_prev_known"] == 1
    pmean = data.loc[known].groupby("player")["log_load_prev"].mean()
    data["load_player_mean"] = data["player"].map(pmean).fillna(0.0)
    data["load_within"] = np.where(known, data["log_load_prev"] - data["load_player_mean"], 0.0)
    model = BinomialBayesMixedGLM.from_formula(
        "reported ~ load_within + load_player_mean + load_prev_known + C(weekday)",
        {"player": "0 + C(player)"},
        data,
    )
    res = model.fit_vb()
    names = list(model.exog_names)
    k = names.index("load_within")
    mean, sd = float(res.fe_mean[k]), float(res.fe_sd[k])
    return {
        "n_player_days": int(len(data)),
        "n_players": int(data["player"].nunique()),
        "coef_load_within": mean,
        "approx_ci95": [mean - 1.96 * sd, mean + 1.96 * sd],
        "method": "BinomialBayesMixedGLM.fit_vb (approximate)",
    }


def engagement_table(table: pd.DataFrame) -> pd.DataFrame:
    """Exploratory (D5). In SoccerMon, daily_load is 0 exactly on days with no logged session, so zero load
    cannot be told apart from not using the app. Split today's report rate by previous-day load (0 / >0) and
    previous-day wellness report."""
    t = table.sort_values(["player", "date"]).copy()
    t["rep_prev"] = t.groupby("player")["reported"].shift(1)
    k = t[(t["load_prev_known"] == 1) & t["rep_prev"].notna()].copy()
    k["zero_prev"] = k["log_load_prev"] == 0
    order = [(False, True), (True, True), (False, False), (True, False)]
    rows = []
    for zero, rep in order:
        g = k[(k["zero_prev"] == zero) & (k["rep_prev"].astype(bool) == rep)]
        rows.append({"prev_zero_load": zero, "prev_reported": rep, "report_rate": float(g["reported"].mean()), "n": int(len(g))})
    return pd.DataFrame(rows)
