"""Day-1 Go/No-Go scan (analysis_plan.md, section 3). Prints counts only, never rows or player IDs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import config, io


def scan(root: Path, archive: Path | None = None) -> dict:
    checks: dict[str, dict] = {}

    def add(key: str, status: str, detail: str) -> None:
        checks[key] = {"status": status, "detail": detail}

    # 1 integrity
    if archive is not None and archive.exists():
        digest = io.md5sum(archive)
        add("1_integrity", "PASS" if digest == config.ARCHIVE_MD5 else "FAIL", f"MD5 {digest}")
    else:
        add("1_integrity", "UNCLEAR", "no archive file given")

    # 2 license files inside the archive
    docs = [p.name for p in root.rglob("*") if p.is_file() and p.name.lower().startswith(("readme", "license", "licence"))]
    add("2_license", "UNCLEAR" if docs else "PASS",
        f"documentation files in archive: {docs or 'none'}; licence stated on the Zenodo record and in the paper: {config.LICENSE}"
        + (" — read the file(s) manually" if docs else ""))

    # 3 schema
    problems, player_sets, date_sets = [], {}, {}
    for rel in config.USED_FILES:
        if not (root / rel).exists():
            problems.append(f"missing file: {rel}")
            continue
        if rel.endswith(".csv"):
            try:
                wide = io.read_wide(root, rel)
                player_sets[rel] = frozenset(wide.columns)
                date_sets[rel] = (wide.index.min(), wide.index.max(), len(wide.index), wide.index.is_unique)
            except Exception as exc:  # noqa: BLE001
                problems.append(f"{rel}: {type(exc).__name__}")
    wellness_sets = {k: v for k, v in player_sets.items() if k.startswith("wellness/")}
    same_players = len(set(wellness_sets.values())) == 1 if wellness_sets else False
    same_dates = len({v[:3] for k, v in date_sets.items() if k.startswith("wellness/")}) == 1
    unique_dates = all(v[3] for v in date_sets.values())
    status = "PASS" if not problems and same_players and same_dates and unique_dates else "FAIL"
    add("3_schema", status,
        f"problems: {problems or 'none'}; same wellness player sets: {same_players}; "
        f"same date index: {same_dates}; dates unique: {unique_dates}")

    # 4 value ranges
    range_notes = []
    if not problems:
        wellness = io.load_wellness(root)
        for item, scale in config.ITEM_SCALES.items():
            s = wellness[item].dropna()
            note = f"{item}: n={len(s)}, min={s.min():g}, max={s.max():g}, decimals={int((s % 1 != 0).sum())}"
            if scale is not None:
                note += f", out_of_scale={int(((s < scale[0]) | (s > scale[1])).sum())}"
            range_notes.append(note)
        add("4_ranges", "UNCLEAR", "; ".join(range_notes) + " (stress upper bound is inconsistent in the documentation; assess manually)")

        # 5 counts
        n_players = wellness["player"].nunique()
        n_reports = int(wellness[list(config.WELLNESS_ITEMS)].notna().any(axis=1).sum())
        teams = wellness.drop_duplicates("player")["team"].value_counts().to_dict()
        ok = n_players == 50
        add("5_counts", "PASS" if ok else "UNCLEAR",
            f"players={n_players} (paper: 50), teams={teams}, wellness report days={n_reports} (paper: 17,002)")
    else:
        add("4_ranges", "FAIL", "skipped because of schema problems")
        add("5_counts", "FAIL", "skipped because of schema problems")

    # 6 scale direction
    add("6_scale_direction", "UNCLEAR",
        "readiness: direction documented (PMData paper, same PmSys app: low = not ready, high = ready for anything). "
        "1-5 items (fatigue, mood, sleep_quality, soreness, stress): only '3 normal, 1–2 below, 4–5 above' documented; "
        "direction unclear. Not inferred from the data (analysis_plan.md D2; see also D8, D9).")

    gate = all(checks[k]["status"] == "PASS" for k in ("1_integrity", "3_schema", "5_counts"))
    return {"go": gate, "checks": checks}


def format_report(result: dict) -> str:
    lines = ["| Check | Status | Detail |", "|---|---|---|"]
    for key, value in result["checks"].items():
        lines.append(f"| {key} | {value['status']} | {value['detail']} |")
    lines.append("")
    lines.append(f"**Decision:** {'GO' if result['go'] else 'NO-GO / wait'} (criterion: checks 1, 3 and 5 must pass)")
    return "\n".join(lines)
