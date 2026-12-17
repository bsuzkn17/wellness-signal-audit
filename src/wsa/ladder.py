"""S4: run the leakage ladder, compute metrics with player-cluster bootstrap, and the shuffled-target check."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config, features, models, splits

SCHEME_LABELS = {
    "V1": "Random rows (80/20)",
    "V2": "V1 + preprocessing fitted on all rows",
    "V3": "Chronological cut, 7-day gap",
    "V4": "Rolling origin (monthly), 7-day gap",
    "V5": "Leave one player out",
    "V6": "Leave one team out",
}


def run_predictions(
    table: pd.DataFrame, seed: int = config.SEED, exploratory: bool = True, *, keep_date: bool = False
) -> pd.DataFrame:
    cols = features.feature_columns()
    pieces = []
    for scheme, folds in splits.all_schemes(table, seed).items():
        for fold in folds:
            splits.check_fold(table, fold)
            train, test = table.iloc[fold.train], table.iloc[fold.test]
            preds = models.baselines(train, test)
            if scheme == "V2":
                preds.update(models.fit_predict_leaky_preprocessing(train, test, cols))
            else:
                preds.update(models.fit_predict(train, test, cols, seed))
            if exploratory and scheme in ("V1", "V3", "V5"):
                preds["X_ridge_playerenc_trainonly"] = models.fit_predict_target_encoding(train, test, cols, leaky=False)
                preds["X_ridge_playerenc_allrows"] = models.fit_predict_target_encoding(train, test, cols, leaky=True)
            frame = pd.DataFrame(preds)
            frame["scheme"] = scheme
            frame["fold"] = fold.name
            frame["player"] = test["player"].to_numpy()
            frame["y"] = test["y"].to_numpy()
            if keep_date:
                frame["date"] = test["date"].to_numpy()
            pieces.append(frame)
    return pd.concat(pieces, ignore_index=True)


def _mae(y, p):
    return float(np.mean(np.abs(y - p)))


def metrics(preds: pd.DataFrame, n_boot: int = config.N_BOOTSTRAP, seed: int = config.SEED) -> pd.DataFrame:
    """Pooled metrics per scheme x method; skill vs persistence with a player-cluster bootstrap 95% CI."""
    method_cols = [c for c in preds.columns if c not in ("scheme", "fold", "player", "y")]
    rng = np.random.default_rng(seed)
    rows = []
    for scheme, g in preds.groupby("scheme", sort=True):
        player_arr = g["player"].to_numpy()
        players = pd.unique(player_arr)
        by_player = {p: np.flatnonzero(player_arr == p) for p in players}
        boot_idx = []
        for _ in range(n_boot):
            pick = rng.choice(players, size=len(players), replace=True)
            boot_idx.append(np.concatenate([by_player[p] for p in pick]))
        y = g["y"].to_numpy()
        ref = g["B2_persistence"].to_numpy()
        for m in method_cols:
            p = g[m].to_numpy()
            if np.isnan(p).all():
                continue
            err = y - p
            skill = 1 - _mae(y, p) / _mae(y, ref)
            boot = []
            for idx in boot_idx:
                boot.append(1 - _mae(y[idx], p[idx]) / _mae(y[idx], ref[idx]))
            rows.append(
                {
                    "scheme": scheme,
                    "scheme_label": SCHEME_LABELS.get(scheme, scheme),
                    "method": m,
                    "n_test": int(len(g)),
                    "n_folds": int(g["fold"].nunique()),
                    "mae": float(np.mean(np.abs(err))),
                    "rmse": float(np.sqrt(np.mean(err**2))),
                    "mse": float(np.mean(err**2)),
                    "skill_vs_persistence": float(skill),
                    "skill_ci_lo": float(np.percentile(boot, 2.5)),
                    "skill_ci_hi": float(np.percentile(boot, 97.5)),
                }
            )
    return pd.DataFrame(rows)


def shuffled_target_check(table: pd.DataFrame, seed: int = config.SEED) -> pd.DataFrame:
    """Null test: permute the target across ALL rows, rerun the ridge on every scheme, compare to B0.

    After a global permutation nothing legitimate links features to the target, so the ridge must not
    beat the training mean (B0). Positive control on V1: a ridge with a player-mean-of-target feature
    computed from all rows (test labels included) versus from training rows only; the leaky arm should
    come out ahead, showing the check can see a label leak.

    (A within-player shuffle, the first design, is not a valid null: the player's level stays
    predictable from real lags and other items, so a well-regularised model legitimately beats a
    7-day mean. See analysis_plan.md, deviation D1.)
    """
    rng = np.random.default_rng(seed + 1)
    shuffled = table.copy()
    shuffled["y"] = rng.permutation(shuffled["y"].to_numpy())
    cols = features.feature_columns()
    rows = []
    for scheme, folds in splits.all_schemes(shuffled, seed).items():
        ys, pr, pb, enc_clean, enc_leaky = [], [], [], [], []
        for fold in folds:
            train, test = shuffled.iloc[fold.train], shuffled.iloc[fold.test]
            if scheme == "V2":
                p = models.fit_predict_leaky_preprocessing(train, test, cols)["M1_ridge"]
            else:
                p = models._clip(models.ridge().fit(train[cols], train["y"]).predict(test[cols]))
            ys.append(test["y"].to_numpy())
            pr.append(p)
            pb.append(models.baselines(train, test)["B0_global_mean"])
            if scheme == "V1":
                enc_clean.append(models.fit_predict_target_encoding(train, test, cols, leaky=False))
                enc_leaky.append(models.fit_predict_target_encoding(train, test, cols, leaky=True))
        y, p, b = (np.concatenate(x) for x in (ys, pr, pb))
        row = {"scheme": scheme, "skill_ridge_vs_global_mean": 1 - _mae(y, p) / _mae(y, b), "n_test": int(len(y))}
        if enc_clean:
            row["control_skill_encoding_trainonly"] = 1 - _mae(y, np.concatenate(enc_clean)) / _mae(y, b)
            row["control_skill_encoding_allrows"] = 1 - _mae(y, np.concatenate(enc_leaky)) / _mae(y, b)
        rows.append(row)
    return pd.DataFrame(rows)
