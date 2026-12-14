"""Output guard: nothing published may carry a player identifier or a per-player series.

Rule (AGENTS.md 4, analysis_plan.md 7): results/ may contain only aggregate, ID-free tables and figures.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ID_PATTERN = re.compile(r"Team[AB]-[0-9A-Za-z]{4,}")
FORBIDDEN_COLUMNS = {"player", "player_id", "player_name"}
TEXT_SUFFIXES = {".csv", ".json", ".jsonl", ".md", ".txt", ".svg", ".html"}


class PrivacyError(ValueError):
    pass


def check_frame(frame: pd.DataFrame, name: str = "table") -> None:
    bad_cols = FORBIDDEN_COLUMNS.intersection(map(str, frame.columns))
    if bad_cols:
        raise PrivacyError(f"{name}: forbidden columns {sorted(bad_cols)}")
    text = frame.astype(str).to_csv(index=True)
    if ID_PATTERN.search(text):
        raise PrivacyError(f"{name}: contains a player identifier")


def check_text(text: str, name: str = "text") -> None:
    if ID_PATTERN.search(text):
        raise PrivacyError(f"{name}: contains a player identifier")


def check_figure(fig, name: str = "figure") -> None:
    from matplotlib.text import Text

    for artist in fig.findobj(Text):
        check_text(artist.get_text(), name)


def save_frame(frame: pd.DataFrame, path: Path) -> None:
    check_frame(frame, path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)


def save_figure(fig, path: Path) -> None:
    check_figure(fig, path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight")


def check_output_dir(directory: Path) -> list[str]:
    """Scan every text-like file in an output folder. Returns the list of offending files."""
    offenders = []
    for path in Path(directory).rglob("*"):
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            if ID_PATTERN.search(path.read_text(encoding="utf-8", errors="ignore")):
                offenders.append(str(path))
        if path.is_file() and path.suffix.lower() == ".csv":
            header = path.read_text(encoding="utf-8", errors="ignore").splitlines()[:1]
            if header and FORBIDDEN_COLUMNS.intersection(h.strip() for h in header[0].split(",")):
                offenders.append(str(path))
    return sorted(set(offenders))
