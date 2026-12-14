"""S4: baselines and models. Everything learned is learned on the training rows of a fold only,
except in the arms that are deliberately leaky (V2 preprocessing, exploratory V2b)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import config

ALPHAS = np.logspace(-2, 3, 12)
LOW, HIGH = config.ITEM_SCALES[config.TARGET]


def _clip(pred: np.ndarray) -> np.ndarray:
    return np.clip(pred, LOW, HIGH)


def baselines(train: pd.DataFrame, test: pd.DataFrame) -> dict[str, np.ndarray]:
    """B0 global mean, B1 player mean, B2 persistence, B3 7-day mean. Fallbacks use training data only."""
    global_mean = float(train["y"].mean())
    player_mean = train.groupby("player")["y"].mean()
    b1 = test["player"].map(player_mean).fillna(global_mean).to_numpy(dtype=float)
    b2 = test["readiness_last"].to_numpy(dtype=float)
    b2 = np.where(np.isnan(b2), b1, b2)
    b3 = test["readiness_lagmean"].to_numpy(dtype=float)
    b3 = np.where(np.isnan(b3), b1, b3)
    return {
        "B0_global_mean": np.full(len(test), global_mean),
        "B1_player_mean": b1,
        "B2_persistence": b2,
        "B3_lag_mean": b3,
    }


def ridge() -> object:
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(), RidgeCV(alphas=ALPHAS))


def hgb(seed: int = config.SEED) -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(
        max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=40,
        early_stopping=True, validation_fraction=0.15, random_state=seed,
    )


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, cols: list[str], seed: int = config.SEED) -> dict[str, np.ndarray]:
    out = {}
    m1 = ridge().fit(train[cols], train["y"])
    out["M1_ridge"] = _clip(m1.predict(test[cols]))
    m2 = hgb(seed).fit(train[cols], train["y"])
    out["M2_hgb"] = _clip(m2.predict(test[cols]))
    return out


def fit_predict_leaky_preprocessing(train: pd.DataFrame, test: pd.DataFrame, cols: list[str]) -> dict[str, np.ndarray]:
    """V2: imputation and scaling learned from train AND test rows (deliberate leak)."""
    both = pd.concat([train[cols], test[cols]])
    imp = SimpleImputer(strategy="median", add_indicator=True).fit(both)
    sc = StandardScaler().fit(imp.transform(both))
    m = RidgeCV(alphas=ALPHAS).fit(sc.transform(imp.transform(train[cols])), train["y"])
    return {"M1_ridge": _clip(m.predict(sc.transform(imp.transform(test[cols]))))}


def fit_predict_target_encoding(train: pd.DataFrame, test: pd.DataFrame, cols: list[str], leaky: bool) -> np.ndarray:
    """Exploratory: ridge + a player-mean-of-target feature, computed from train only or from all rows."""
    source = pd.concat([train, test]) if leaky else train
    enc = source.groupby("player")["y"].mean()
    fallback = float(train["y"].mean())
    tr = train[cols].assign(player_mean_y=train["player"].map(enc).fillna(fallback))
    te = test[cols].assign(player_mean_y=test["player"].map(enc).fillna(fallback))
    m = ridge().fit(tr, train["y"])
    return _clip(m.predict(te))
