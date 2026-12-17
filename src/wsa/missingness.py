"""S2: is not-reporting related to the previous day's load?

Model (analysis_plan.md, S2): logit P(reported) ~ log1p(load_{t-1}) + weekday + player fixed effects,
standard errors clustered by player. "No load recorded" is kept separate from "zero load".
"""

from __future__ import annotations

import inspect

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


def _fit_vb_seeded(model, seed: int):
    """Run ``model.fit_vb`` with a fixed seed on any supported statsmodels version.

    statsmodels >= 0.15 takes ``rng``; 0.14 draws its start values from numpy's global RNG, so there the
    global state is seeded for the call and restored afterwards.
    """
    if "rng" in inspect.signature(model.fit_vb).parameters:
        return model.fit_vb(rng=seed)
    state = np.random.get_state()
    try:
        np.random.seed(seed)
        return model.fit_vb()
    finally:
        np.random.set_state(state)


def fit_glmm(table: pd.DataFrame, seed: int = 0) -> dict:
    """Sensitivity model (deviation D3): random-intercept logistic regression with a Mundlak term.

    logit P(reported) ~ load_within + load_player_mean + load_prev_known + weekday + (1 | player)

    Unlike the fixed-effects model, players who always (or never) report stay in the sample. The
    player mean of the load (Mundlak 1978) separates the between-player association, so the
    within-player coefficient keeps the same meaning as in the primary model. Fitted with statsmodels'
    variational Bayes GLMM; the result is an approximate posterior mean and SD.

    ``seed`` sets the variational-Bayes starting values, so the same table and seed give the same
    estimate. statsmodels >= 0.15 receives it as ``rng``; on 0.14 it seeds numpy's global RNG for the
    call and the previous global state is restored afterwards (see ``_fit_vb_seeded``).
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
    res = _fit_vb_seeded(model, seed)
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


def _fe_logit(data: pd.DataFrame, cols: list[str], key: str) -> dict:
    """Player fixed-effects logit with weekday dummies and player-clustered SEs; returns one coefficient."""
    data = data.copy()
    data["reported"] = data["reported"].astype(int)
    data = data[data.groupby("player")["reported"].transform(lambda s: s.nunique() > 1)]
    X = pd.concat(
        [
            data[cols],
            pd.get_dummies(data["weekday"], prefix="wd", drop_first=True, dtype=float),
            pd.get_dummies(data["player"], prefix="p", drop_first=True, dtype=float),
        ],
        axis=1,
    )
    X = sm.add_constant(X, has_constant="add").astype(float)
    res = sm.GLM(data["reported"].astype(float), X, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(data["player"])[0]}
    )
    lo, hi = (float(x) for x in res.conf_int().loc[key])
    coef = float(res.params[key])
    return {"coef": coef, "ci95": [lo, hi], "odds_ratio": float(np.exp(coef)), "n_players": int(data["player"].nunique()),
            "n_player_days": int(len(data)), "report_rate": float(data["reported"].mean())}


def exploratory_d5(table: pd.DataFrame, sessions: pd.DataFrame) -> tuple[dict, dict]:
    """Exploratory analyses of deviation D5 (not pre-registered). Returns two ID-free dictionaries.

    1. Models: (a) the S2 model restricted to days after a day with positive logged load;
       (b) an indicator for "previous day had zero load" instead of log load, on days whose previous day is known.
    2. Data structure: is daily_load == 0 exactly the days without a logged session?
    """
    t = table.sort_values(["player", "date"]).copy()
    after_training = t[(t["load_prev_known"] == 1) & (t["log_load_prev"] > 0)]
    known = t[t["load_prev_known"] == 1].copy()
    known["rest_prev"] = (known["log_load_prev"] == 0).astype(float)
    models = {
        "note": "EXPLORATORY, not pre-registered (analysis_plan.md D5)",
        "training_days_only_log_load": _fe_logit(after_training, ["log_load_prev"], "log_load_prev"),
        "rest_prev_indicator": _fe_logit(known, ["rest_prev"], "rest_prev"),
    }

    keys = set(zip(sessions["player"], sessions["date"]))
    with_load = t[t["daily_load"].notna()].copy()
    with_load["has_session"] = [(p, d) in keys for p, d in zip(with_load["player"], with_load["date"])]
    cross = with_load.groupby([with_load["daily_load"] > 0, "has_session"]).size()
    t["rep_prev"] = t.groupby("player")["reported"].shift(1)
    prev_known = t[t["load_prev_known"] == 1]
    eng = engagement_table(table)
    structure = {
        "note": "EXPLORATORY (D5): is zero load rest or non-use?",
        "zero_load_iff_no_session": {f"{pos}_{sess}": int(cross.get((pos, sess), 0))
                                     for pos in (False, True) for sess in (False, True)},
        "prev_wellness_reported_rate": {
            "prev_zero_load": float(prev_known.loc[prev_known["log_load_prev"] == 0, "rep_prev"].mean()),
            "prev_positive_load": float(prev_known.loc[prev_known["log_load_prev"] > 0, "rep_prev"].mean()),
        },
        "report_rate_by_prev_zero_and_prev_reported": {
            f"zero={bool(r.prev_zero_load)},prev_rep={bool(r.prev_reported)}": {"rate": round(float(r.report_rate), 3), "n": int(r.n)}
            for r in eng.itertuples()
        },
    }
    return models, structure
