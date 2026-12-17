"""Registry of reportable values, built only from committed aggregate results.

Reads ``summary.json`` and a few CSVs under ``results/real/tables/``; never raw data.
Keys from JSON leaves keep their dotted path; computed keys start with ``derived.``.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

# Gradient boosting is not run under V2 by design (docs/results.md, footnote 1),
# so the "V1-V5" range keys cover exactly these four schemes.
_SCHEMES_V1_V5 = ["V1", "V3", "V4", "V5"]


def _leaves(node, prefix: str, out: dict[str, float]) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            _leaves(v, f"{prefix}.{k}" if prefix else str(k), out)
    elif isinstance(node, bool) or isinstance(node, list):
        return
    elif isinstance(node, (int, float)):
        if not (isinstance(node, float) and math.isnan(node)):
            if prefix in out:
                raise ValueError(f"registry key collision: {prefix!r} is produced twice by summary.json")
            if prefix.startswith("derived."):
                raise ValueError(f"registry key {prefix!r} from summary.json starts with the reserved 'derived.'")
            out[prefix] = node


def _row(df: pd.DataFrame, key: str, **conds) -> pd.Series:
    mask = pd.Series(True, index=df.index)
    for col, val in conds.items():
        mask &= df[col] == val
    sub = df[mask]
    if len(sub) != 1:
        raise KeyError(f"{key}: expected 1 source row for {conds}, found {len(sub)}")
    return sub.iloc[0]


def build_registry(results_dir: Path) -> dict[str, float]:
    results_dir = Path(results_dir)
    reg: dict[str, float] = {}
    summary = json.loads((results_dir / "summary.json").read_text())
    _leaves(summary, "", reg)

    def need(key: str) -> float:
        if key not in reg:
            raise KeyError(key)
        return reg[key]

    reg["derived.s1.report_days"] = need("S2.report_rate") * need("S2.n_player_days")
    stress = "S1.items.stress"
    reg["derived.s1.stress.n_low_sd"] = (
        need(f"{stress}.share_within_sd_lt_0.25") * need(f"{stress}.players")
    )

    tables = results_dir / "tables"

    s3 = pd.read_csv(tables / "s3_two_level_correlations.csv")
    base = "derived.s3.two_level.fatigue_soreness"
    row = _row(s3, f"{base}.r_between", item_a="fatigue", item_b="soreness")
    reg[f"{base}.r_between"] = float(row["r_between"])
    reg[f"{base}.r_within"] = float(row["r_within"])

    d13 = pd.read_csv(tables / "d13_skill_vs_7day_mean.csv")
    # Pinned to V1, V3, V4, V5: a missing row must fail loudly, not narrow the range.
    rows = [_row(d13, "derived.s4.hgb.skill_vs_7day.min_v1_v5", scheme=v, method="M2_hgb")
            for v in _SCHEMES_V1_V5]
    for v in ("V1", "V3", "V4", "V5", "V6"):
        p = f"derived.s4.{v.lower()}.hgb.skill_vs_7day"
        row = _row(d13, p, scheme=v, method="M2_hgb")
        reg[p] = float(row["skill"])
        reg[f"{p}.lo"] = float(row["skill_ci_lo"])
        reg[f"{p}.hi"] = float(row["skill_ci_hi"])

    skills = [float(r["skill"]) for r in rows]
    gains = [float(r["mae_gain_points"]) for r in rows]
    reg["derived.s4.hgb.skill_vs_7day.min_v1_v5"] = min(skills)
    reg["derived.s4.hgb.skill_vs_7day.max_v1_v5"] = max(skills)
    reg["derived.s4.hgb.gain_points.min_v1_v5"] = min(gains)
    reg["derived.s4.hgb.gain_points.max_v1_v5"] = max(gains)

    h1 = pd.read_csv(tables / "d13_same_row_h1.csv")
    p = "derived.h1.same_rows.v1_v5.hgb"
    row = _row(h1, f"{p}.gain_base", base="V1", scheme="V5", method="M2_hgb")
    reg[f"{p}.gain_base"] = float(row["skill_vs_ref_base"])
    reg[f"{p}.gain_other"] = float(row["skill_vs_ref_other"])

    s5c = pd.read_csv(tables / "s5_contrast.csv")
    for v in ("V4", "V5"):
        k = f"derived.s5.{v.lower()}.hgb.contrast_low_minus_high"
        reg[k] = float(_row(s5c, k, scheme=v)["skill_M2_vs_B3_low_minus_high"])
    s5g = pd.read_csv(tables / "s5_groups.csv")
    reg["derived.s5.groups.mean_size"] = float(s5g["size"].mean())
    infl = pd.read_csv(tables / "d13_s5_influence.csv")
    for v in ("V4", "V5"):
        k = f"derived.s5.influence.{v.lower()}.high.skill_without_top_k"
        reg[k] = float(_row(infl, k, scheme=v, group="high")["skill_without_top_k"])
    return reg
