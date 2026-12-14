"""Append-only run log (AGENTS.md rule 12)."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from pathlib import Path

from . import config
from .privacy import check_text


REPO_ROOT = Path(__file__).resolve().parents[2]


def _commit() -> str:
    """Short commit hash of the repository, with "-dirty" if tracked files outside results/ have uncommitted changes.

    Output files under results/ are written during a run, so they are excluded from the dirty check.
    """
    try:
        git = ["git", "-C", str(REPO_ROOT)]
        out = subprocess.run(git + ["rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True)
        dirty = subprocess.run(git + ["status", "--porcelain", "--", ".", ":(exclude)results"],
                               capture_output=True, text=True).stdout.strip()
        return out.stdout.strip() + ("-dirty" if dirty else "")
    except Exception:  # noqa: BLE001
        return "no-git"


def append(log_path: Path, step: str, data_source: str, data_md5: str | None, payload: dict) -> dict:
    record = {
        "time_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "commit": _commit(),
        "step": step,
        "data_source": data_source,
        "data_md5": data_md5,
        "seed": config.SEED,
        "payload": payload,
    }
    line = json.dumps(record, ensure_ascii=False, default=float)
    check_text(line, "run_log")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return record
