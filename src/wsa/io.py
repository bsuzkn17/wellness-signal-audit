"""Download, verification and loading of the SoccerMon subjective archive.

Only the files listed in ``config.USED_FILES`` are ever opened. Paths inside the excluded
folders (injury, illness, game-performance, objective) are refused.
"""

from __future__ import annotations

import hashlib
import json
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from . import config


class ExcludedPathError(PermissionError):
    """Raised when code tries to open data that the analysis plan excludes."""


def md5sum(path: Path) -> str:
    digest = hashlib.md5()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_archive(dest_dir: Path) -> Path:
    """Download subjective.zip from Zenodo (the human runs this; it needs network access to zenodo.org)."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / config.ARCHIVE_NAME
    if not target.exists():
        urllib.request.urlretrieve(config.ARCHIVE_URL, target)  # noqa: S310 (fixed https URL)
    return target


def verify_archive(path: Path) -> str:
    digest = md5sum(path)
    if digest != config.ARCHIVE_MD5:
        raise ValueError(f"MD5 mismatch for {path.name}: got {digest}, expected {config.ARCHIVE_MD5}")
    return digest


def extract_archive(archive: Path, dest_dir: Path) -> Path:
    """Extract only the files this project uses. Excluded folders are never written to disk."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        for member in zf.namelist():
            parts = Path(member).parts
            if any(part in config.EXCLUDED_DIRS for part in parts):
                continue
            if member.endswith("/"):
                continue
            rel = _relative_to_subjective(Path(member))
            if rel is None or rel.as_posix() not in config.USED_FILES and not _is_doc(rel):
                continue
            out = dest_dir / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(zf.read(member))
    return dest_dir


def _is_doc(rel: Path) -> bool:
    return rel.name.lower().startswith(("readme", "license", "licence"))


def _relative_to_subjective(member: Path) -> Path | None:
    parts = list(member.parts)
    # strip any leading "subjective" folders (the archive may nest them)
    while parts and parts[0] == "subjective":
        parts.pop(0)
    return Path(*parts) if parts else None


def find_root(raw_dir: Path) -> Path:
    """Return the folder that contains wellness/ and training-load/."""
    for candidate in (raw_dir, raw_dir / "subjective", raw_dir / "subjective" / "subjective"):
        if (candidate / "wellness").is_dir():
            return candidate
    raise FileNotFoundError(f"No wellness/ folder under {raw_dir}")


def _guard(root: Path, relative: str) -> Path:
    rel = Path(relative)
    if any(part in config.EXCLUDED_DIRS for part in rel.parts):
        raise ExcludedPathError(f"{relative} is excluded by the analysis plan")
    if relative not in config.USED_FILES:
        raise ExcludedPathError(f"{relative} is not in config.USED_FILES")
    return root / rel


def read_wide(root: Path, relative: str) -> pd.DataFrame:
    """Read a date x player table and return it with a DatetimeIndex and player columns only."""
    frame = pd.read_csv(_guard(root, relative), dtype=str)
    date_col = frame.columns[0]
    dates = pd.to_datetime(frame[date_col].str.strip(), format=config.DATE_FORMAT, errors="raise")
    players = [c for c in frame.columns[1:] if c.startswith(config.PLAYER_PREFIXES)]
    unexpected = [c for c in frame.columns[1:] if not c.startswith(config.PLAYER_PREFIXES)]
    if unexpected:
        raise ValueError(f"{relative}: unexpected non-player columns {len(unexpected)}")
    values = frame[players].apply(lambda s: pd.to_numeric(s.str.strip().replace("", pd.NA), errors="coerce"))
    values.index = pd.DatetimeIndex(dates, name="date")
    values.columns.name = "player"
    return values


def wide_to_long(wide: pd.DataFrame, value_name: str) -> pd.DataFrame:
    long = wide.stack(future_stack=True).rename(value_name).reset_index()
    long["team"] = long["player"].str.split("-").str[0]
    return long


def load_wellness(root: Path) -> pd.DataFrame:
    """Long table: one row per player x date (all dates in the files), one column per wellness item."""
    frames = []
    for item in config.WELLNESS_ITEMS:
        frames.append(wide_to_long(read_wide(root, f"wellness/{item}.csv"), item).set_index(["player", "date", "team"]))
    table = pd.concat(frames, axis=1).reset_index()
    return table.sort_values(["player", "date"]).reset_index(drop=True)


def load_daily_load(root: Path) -> pd.DataFrame:
    return wide_to_long(read_wide(root, "training-load/daily_load.csv"), "daily_load")


def load_sessions(root: Path) -> pd.DataFrame:
    path = _guard(root, "training-load/session.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for player, records in payload.items():
        for record in records:
            rows.append(
                {
                    "player": player,
                    "date": pd.to_datetime(str(record["date"]).strip(), format=config.DATE_FORMAT),
                    "duration": pd.to_numeric(record.get("duration"), errors="coerce"),
                    "rpe": pd.to_numeric(record.get("rpe"), errors="coerce"),
                    "srpe": pd.to_numeric(record.get("srpe"), errors="coerce"),
                }
            )
    sessions = pd.DataFrame(rows)
    if not sessions.empty:
        sessions["team"] = sessions["player"].str.split("-").str[0]
    return sessions
