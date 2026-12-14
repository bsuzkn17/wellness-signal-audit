"""S3: within-player vs between-player structure of the wellness items."""

from __future__ import annotations

import itertools
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from . import config


def icc1(data: pd.DataFrame, item: str) -> float:
    """ICC(1) from a one-way random-effects ANOVA with unequal group sizes."""
    d = data[["player", item]].dropna()
    groups = d.groupby("player")[item]
    n_i = groups.size()
    k = len(n_i)
    n = n_i.sum()
    if k < 2:
        return float("nan")
    grand = d[item].mean()
    ss_between = float((n_i * (groups.mean() - grand) ** 2).sum())
    ss_within = float(((d[item] - groups.transform("mean")) ** 2).sum())
    ms_between = ss_between / (k - 1)
    ms_within = ss_within / (n - k)
    n0 = (n - (n_i**2).sum() / n) / (k - 1)
    var_between = max((ms_between - ms_within) / n0, 0.0)
    return float(var_between / (var_between + ms_within))


def icc_table(data: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({"item": list(config.WELLNESS_ITEMS), "icc1": [icc1(data, i) for i in config.WELLNESS_ITEMS]})


def two_level_correlations(data: pd.DataFrame) -> pd.DataFrame:
    """Pairwise correlations between player means (between) and person-centred values (within)."""
    items = list(config.WELLNESS_ITEMS)
    means = data.groupby("player")[items].mean()
    centred = data[items] - data.groupby("player")[items].transform("mean")
    rows = []
    for a, b in itertools.combinations(items, 2):
        between = means[[a, b]].dropna()
        within = centred[[a, b]].dropna()
        rows.append(
            {
                "item_a": a,
                "item_b": b,
                "r_between": float(between[a].corr(between[b])) if len(between) > 2 else np.nan,
                "r_within": float(within[a].corr(within[b])) if len(within) > 2 else np.nan,
                "n_players": int(len(between)),
                "n_obs": int(len(within)),
            }
        )
    out = pd.DataFrame(rows)
    out["sign_differs"] = np.sign(out["r_between"]) != np.sign(out["r_within"])
    return out


def mixed_model(data: pd.DataFrame, outcome: str = "readiness", predictor: str = "fatigue") -> dict:
    """outcome ~ predictor_within + predictor_between + (1 | player)."""
    d = data[["player", outcome, predictor]].dropna().copy()
    d["between"] = d.groupby("player")[predictor].transform("mean")
    d["within"] = d[predictor] - d["between"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = smf.mixedlm(f"{outcome} ~ within + between", d, groups=d["player"]).fit(reml=True)
    ci = res.conf_int()
    return {
        "outcome": outcome,
        "predictor": predictor,
        "n_obs": int(len(d)),
        "n_players": int(d["player"].nunique()),
        "beta_within": float(res.params["within"]),
        "beta_within_ci95": [float(ci.loc["within", 0]), float(ci.loc["within", 1])],
        "beta_between": float(res.params["between"]),
        "beta_between_ci95": [float(ci.loc["between", 0]), float(ci.loc["between", 1])],
    }
