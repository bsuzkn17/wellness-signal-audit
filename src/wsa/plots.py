"""Aggregate, ID-free figures. Every figure goes through privacy.save_figure.

Colours follow the reference data-viz palette: series 1 blue, series 2 orange, text inks
#191919 / #666666, recessive grid. Baselines are drawn in neutral grey.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import config  # noqa: E402
from .privacy import save_figure  # noqa: E402

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#9c9c9c"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


ITEM_NAMES = {"fatigue": "Fatigue", "mood": "Mood", "readiness": "Readiness", "sleep_duration": "Sleep duration",
              "sleep_quality": "Sleep quality", "soreness": "Soreness", "stress": "Stress (higher = less stressed)"}


def _name(item: str) -> str:
    return ITEM_NAMES.get(item, item)


def _style(ax) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GREY)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _caption(fig, synthetic: bool) -> None:
    if synthetic:
        fig.text(0.01, -0.09, "SYNTHETIC DATA — not a finding about real athletes", color="#ec4647",
                 fontsize=9, fontweight="bold", ha="left", va="top")
    else:
        fig.text(0.01, -0.09, "Data: SoccerMon (Midoglu et al. 2024), CC BY 4.0", color=INK2, fontsize=8, ha="left", va="top")


def ladder(metrics: pd.DataFrame, out: Path, synthetic: bool) -> None:
    schemes = ["V1", "V2", "V3", "V4", "V5", "V6"]
    labels = {
        "V1": "V1 Random rows", "V2": "V2 + leaky preprocessing", "V3": "V3 Chronological",
        "V4": "V4 Rolling origin", "V5": "V5 Leave one player out", "V6": "V6 Leave one team out",
    }
    series = [("B3_lag_mean", "7-day mean (baseline)", GREY, -0.2), ("M1_ridge", "Ridge", BLUE, 0.0),
              ("M2_hgb", "Gradient boosting", ORANGE, 0.2)]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    y = np.arange(len(schemes))[::-1]
    for method, name, color, dy in series:
        sub = metrics[metrics["method"] == method].set_index("scheme").reindex(schemes)
        ok = sub["skill_vs_persistence"].notna().to_numpy()
        ax.errorbar(sub["skill_vs_persistence"][ok], y[ok] + dy,
                    xerr=[(sub["skill_vs_persistence"] - sub["skill_ci_lo"])[ok], (sub["skill_ci_hi"] - sub["skill_vs_persistence"])[ok]],
                    fmt="o", color=color, ms=6, elinewidth=2, capsize=0, label=name)
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(y, [labels[s] for s in schemes], color=INK)
    ax.set_xlabel("Skill over the previous value (1 − MAE_method / MAE_previous value)", color=INK2, fontsize=9)
    ax.set_title("Same model, different validation: skill in readiness prediction", color=INK, fontsize=11, loc="left", pad=32)
    ax.legend(frameon=False, fontsize=9, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3)
    shown = metrics[metrics["method"].isin([m for m, *_ in series])]
    ax.set_xlim(min(-0.05, float(shown["skill_ci_lo"].min()) - 0.02), max(0.2, float(shown["skill_ci_hi"].max()) + 0.02))
    _style(ax)
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)


def within_sd(metrics: pd.DataFrame, out: Path, synthetic: bool) -> None:
    items = [i for i in config.WELLNESS_ITEMS if i != "sleep_duration"]
    fig, axes = plt.subplots(2, 3, figsize=(8.6, 4.8), sharey=False)
    likert = metrics[metrics["item"].isin(config.SD_THRESHOLD_ITEMS)]["within_sd"]
    top = float(likert.max()) * 1.05 if len(likert.dropna()) else 1.0
    for ax, item in zip(axes.flat, items):
        v = np.sort(metrics.loc[metrics["item"] == item, "within_sd"].dropna().to_numpy())
        ax.plot(np.arange(len(v)), v, "o", ms=3.5, color=BLUE)
        if item in config.SD_THRESHOLD_ITEMS:
            ax.axhline(config.LOW_WITHIN_SD, color=INK2, linewidth=1, linestyle="--")
            share = float((v < config.LOW_WITHIN_SD).mean()) if len(v) else float("nan")
            ax.set_title(f"{_name(item)}  (SD < {config.LOW_WITHIN_SD}: {100 * share:.0f}%)", fontsize=8.5, color=INK, loc="left")
            ax.set_ylim(0, top)
        else:
            ax.set_title(f"{_name(item)}  (1–10 scale, own axis)", fontsize=8.5, color=INK, loc="left")
        ax.set_xticks([])
        _style(ax)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
    fig.supxlabel("Players (unlabelled, sorted ascending)", fontsize=9, color=INK2)
    fig.supylabel("Within-player standard deviation", fontsize=9, color=INK2)
    fig.suptitle("How much does each player's answer change from day to day? (1–5 items share one axis)", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout()
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)


def icc(table: pd.DataFrame, out: Path, synthetic: bool) -> None:
    t = table.sort_values("icc1")
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.barh([_name(i) for i in t["item"]], t["icc1"], color=BLUE, height=0.55)
    for yv, v in enumerate(t["icc1"]):
        ax.text(v + 0.01, yv, f"{v:.2f}", va="center", fontsize=9, color=INK)
    ax.set_xlim(0, max(0.6, float(t["icc1"].max()) + 0.1))
    ax.set_xlabel("Between-player share of variance (ICC(1))", fontsize=9, color=INK2)
    ax.set_title("How much of an answer is 'who you are' and how much is 'that day'?", fontsize=11, color=INK, loc="left")
    _style(ax)
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)


def two_level(corr: pd.DataFrame, out: Path, synthetic: bool) -> None:
    sub = corr[(corr["item_a"] == config.TARGET) | (corr["item_b"] == config.TARGET)].copy()
    sub["other"] = np.where(sub["item_a"] == config.TARGET, sub["item_b"], sub["item_a"])
    sub = sub.sort_values("r_within")
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    y = np.arange(len(sub))
    ax.hlines(y, sub["r_within"], sub["r_between"], color=GRID, linewidth=2)
    ax.plot(sub["r_within"], y, "o", ms=7, color=BLUE, label="Within player (daily deviations)")
    ax.plot(sub["r_between"], y, "o", ms=7, color=ORANGE, label="Between players (player means)")
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(y, [_name(i) for i in sub["other"]], color=INK)
    ax.set_xlim(-1, 1)
    ax.set_xlabel(f"Correlation with {_name(config.TARGET).lower()}", fontsize=9, color=INK2)
    ax.set_title("The same relationship can look different at two levels", fontsize=11, color=INK, loc="left", pad=26)
    ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0, 1.02), ncol=2)
    _style(ax)
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)


def report_rate_by_load(table: pd.DataFrame, out: Path, synthetic: bool) -> pd.DataFrame:
    known = table[table["load_prev_known"] == 1].copy()
    known["load_bin"] = np.where(known["log_load_prev"] == 0, "0 (no record)", None)
    pos = known["log_load_prev"] > 0
    _, edges = pd.qcut(known.loc[pos, "log_load_prev"], 4, retbins=True)
    au = np.expm1(edges)
    qlabels = [f"Q{i + 1}\n{au[i]:.0f}–{au[i + 1]:.0f} AU" for i in range(4)]
    known.loc[pos, "load_bin"] = pd.qcut(known.loc[pos, "log_load_prev"], 4, labels=["Q1", "Q2", "Q3", "Q4"]).astype(str)
    order = ["0 (no record)", "Q1", "Q2", "Q3", "Q4"]
    rate = known.groupby("load_bin")["reported"].agg(["mean", "size"]).reindex(order).reset_index()
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(rate["load_bin"], rate["mean"], color=BLUE, width=0.6)
    for xv, (m, n) in enumerate(zip(rate["mean"], rate["size"])):
        ax.text(xv, m + 0.01, f"{100 * m:.0f}%\n(n={n})", ha="center", fontsize=8, color=INK)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Next-day wellness report rate", fontsize=9, color=INK2)
    ax.set_xticks(range(5), ["0\n(no session logged)"] + qlabels, fontsize=8)
    ax.set_xlabel("Previous-day load: self-reported sRPE (RPE × minutes, AU); \"0\" = no session logged, so rest and\nunlogged days look the same", fontsize=8, color=INK2)
    ax.set_title("Is the questionnaire skipped more often after heavy days?", fontsize=11, color=INK, loc="left")
    _style(ax)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)
    return rate.rename(columns={"mean": "report_rate", "size": "n_player_days"})


def report_rate_by_engagement(rate: pd.DataFrame, out: Path, synthetic: bool) -> None:
    """Exploratory (D5): today's report rate split by previous-day load (zero/positive) and previous-day report."""
    labels = ["Load: yes\nReport: yes", "Load: no\nReport: yes",
              "Load: yes\nReport: no", "Load: no\nReport: no"]
    fig, ax = plt.subplots(figsize=(6.8, 3.2))
    ax.bar(labels, rate["report_rate"], color=[BLUE, BLUE, ORANGE, ORANGE], width=0.6)
    for xv, (m, n) in enumerate(zip(rate["report_rate"], rate["n"])):
        ax.text(xv, m + 0.02, f"{100 * m:.0f}%\n(n={n})", ha="center", fontsize=8, color=INK)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Report rate today", fontsize=9, color=INK2)
    ax.set_xlabel("Previous day", fontsize=9, color=INK2)
    ax.set_title("Report rate by previous-day load record and report (exploratory)", fontsize=11, color=INK, loc="left")
    ax.tick_params(axis="x", labelsize=8)
    _style(ax)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)


def s5_by_group(metrics: pd.DataFrame, out: Path, synthetic: bool) -> None:
    """S5: persistence error and model skill over the 7-day mean, by response-variability tertile."""
    labels = {"low": "Low", "mid": "Middle", "high": "High"}
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.4))
    groups = ["low", "mid", "high"]
    x = np.arange(len(groups))
    for k, (scheme, color, name) in enumerate((("V4", BLUE, "Rolling origin"), ("V5", ORANGE, "Leave one player out"))):
        sub = metrics[metrics["scheme"] == scheme].set_index("group").reindex(groups)
        dx = -0.12 if k == 0 else 0.12
        axes[0].plot(x + dx, sub["mae_B2_persistence"], "o", color=color, ms=7, label=name)
        axes[1].errorbar(x + dx, sub["skill_M2_vs_B3"],
                         yerr=[sub["skill_M2_vs_B3"] - sub["skill_M2_vs_B3_lo"], sub["skill_M2_vs_B3_hi"] - sub["skill_M2_vs_B3"]],
                         fmt="o", color=color, ms=7, elinewidth=2, capsize=0, label=name)
    axes[0].set_title("Error of the previous value (MAE)", fontsize=10, color=INK, loc="left")
    axes[1].set_title("Gradient boosting skill over the 7-day mean", fontsize=10, color=INK, loc="left")
    axes[1].axhline(0, color=INK2, linewidth=1)
    for ax in axes:
        ax.set_xticks(x, [labels[g] for g in groups], color=INK)
        ax.set_xlabel("Player's response variability (entropy tertile)", fontsize=9, color=INK2)
        _style(ax)
        ax.grid(axis="x", visible=False)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Does response variability change forecast skill?", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout()
    _caption(fig, synthetic)
    save_figure(fig, out)
    plt.close(fig)
