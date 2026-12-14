"""Synthetic data in the SoccerMon subjective layout, with KNOWN planted properties.

Purpose: test that every analysis step recovers effects we put in on purpose, before it is run
on the real data. Nothing computed on synthetic data is a finding about real athletes.

Planted properties (see ``PLANTED``):
  * player-level intercepts -> between-player variance in every item (ICC > 0)
  * an AR(1) daily latent state -> day-to-day autocorrelation (persistence is a strong baseline)
  * a share of "straight-liners" who mostly answer the same value on all 1-5 items
  * reporting probability that DECREASES with the previous day's load (non-random missingness)
  * an excluded injury/ folder, so the loader's refusal to read it can be tested
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

PLANTED = {
    "n_team_a": 27,
    "n_team_b": 23,
    "straightliner_share": 0.12,
    "missing_load_beta": -0.35,  # logit change in P(report) per unit log1p(load_{t-1})
    "ar1_phi": 0.7,
    "start": "2020-01-01",
    "end": "2021-12-31",
}


def _player_ids(rng: np.random.Generator, team: str, n: int) -> list[str]:
    return [f"{team}-{rng.integers(16**7, 16**8):08x}" for _ in range(n)]


def generate(out_dir: Path, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(PLANTED["start"], PLANTED["end"], freq="D")
    players = _player_ids(rng, "TeamA", PLANTED["n_team_a"]) + _player_ids(rng, "TeamB", PLANTED["n_team_b"])
    n_days = len(dates)

    items = {k: np.full((n_days, len(players)), np.nan) for k in config.WELLNESS_ITEMS}
    load = np.full((n_days, len(players)), np.nan)
    sessions: dict[str, list[dict]] = {}
    straightliners = set(rng.choice(len(players), int(round(PLANTED["straightliner_share"] * len(players))), replace=False))

    for j, pid in enumerate(players):
        start = rng.integers(0, 200)
        stop = n_days - rng.integers(0, 200)
        intercept = rng.normal(0, 1)
        base_report = rng.normal(1.2, 0.8)
        z = 0.0
        prev_load = 0.0
        sessions[pid] = []
        for t in range(start, stop):
            weekday = dates[t].weekday()
            train_today = weekday != 6 and rng.random() < 0.85
            day_load = float(np.round(rng.lognormal(6.0, 0.4))) if train_today else 0.0
            load[t, j] = day_load
            if train_today:
                duration = float(rng.integers(45, 120))
                rpe = float(np.clip(np.round(day_load / duration), 1, 10))
                sessions[pid].append(
                    {"date": dates[t].strftime(config.DATE_FORMAT), "duration": duration, "rpe": rpe, "srpe": day_load}
                )
            z = PLANTED["ar1_phi"] * z + rng.normal(0, 0.7) - 0.0004 * (prev_load - 300)
            logit = base_report + PLANTED["missing_load_beta"] * np.log1p(prev_load) + 0.25 * (weekday < 5)
            prev_load = day_load
            if rng.random() > 1 / (1 + np.exp(-logit)):
                continue  # no report today
            if j in straightliners and rng.random() < 0.8:
                for k in config.LIKERT_1_5:
                    items[k][t, j] = 3
                items["stress"][t, j] = 3
                items["readiness"][t, j] = 6
            else:
                noise = lambda s: rng.normal(0, s)  # noqa: E731
                items["readiness"][t, j] = np.clip(np.round(6 + 1.0 * intercept + 1.3 * z + noise(0.8)), 1, 10)
                items["fatigue"][t, j] = np.clip(np.round(3 + 0.5 * intercept + 0.7 * z + noise(0.6)), 1, 5)
                items["mood"][t, j] = np.clip(np.round(3.2 + 0.4 * intercept + 0.5 * z + noise(0.6)), 1, 5)
                items["sleep_quality"][t, j] = np.clip(np.round(3.1 + 0.3 * intercept + 0.4 * z + noise(0.7)), 1, 5)
                items["soreness"][t, j] = np.clip(np.round(3 + 0.3 * intercept + 0.5 * z + noise(0.7)), 1, 5)
                items["stress"][t, j] = np.clip(np.round(3 - 0.3 * intercept - 0.4 * z + noise(0.7)), 1, 5)
            items["sleep_duration"][t, j] = np.round(np.clip(rng.normal(7.6 + 0.3 * intercept, 0.8), 4, 11), 2)

    out_dir = Path(out_dir)
    (out_dir / "wellness").mkdir(parents=True, exist_ok=True)
    (out_dir / "training-load").mkdir(parents=True, exist_ok=True)
    (out_dir / "injury").mkdir(parents=True, exist_ok=True)

    def write_wide(matrix: np.ndarray, path: Path, label: str) -> None:
        frame = pd.DataFrame(matrix, columns=players)
        frame = frame.map(lambda v: "" if pd.isna(v) else (str(int(v)) if float(v).is_integer() else str(v)))
        frame.insert(0, label, dates.strftime(config.DATE_FORMAT))
        frame.to_csv(path, index=False)

    for k, matrix in items.items():
        write_wide(matrix, out_dir / "wellness" / f"{k}.csv", "Date")
    write_wide(load, out_dir / "training-load" / "daily_load.csv", "Date")
    (out_dir / "training-load" / "session.json").write_text(json.dumps(sessions), encoding="utf-8")
    (out_dir / "injury" / "injury.csv").write_text("player_name,timestamp\nSYNTHETIC,01.01.2020\n", encoding="utf-8")
    return {"players": players, "straightliners": sorted(players[i] for i in straightliners), **PLANTED}
