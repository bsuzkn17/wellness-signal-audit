#!/usr/bin/env python3
"""Pre-publication check. Run from the repository root:

    python scripts/prepublish_check.py            # all checks
    python scripts/prepublish_check.py --no-tests # skip the (slow) test suite

Exits non-zero if any check fails.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wsa.privacy import ID_PATTERN  # noqa: E402

# made-up IDs used on purpose to test the privacy guard
ALLOWED_FAKE_IDS = {"TeamA-0000aaaa", "TeamB-deadbeef", "TeamA-1a2b3c4d"}
TEXT_SUFFIXES = {".py", ".md", ".csv", ".json", ".jsonl", ".txt", ".toml", ".yml", ".yaml", ".cfg"}


def tracked_files() -> list[str]:
    return subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()


def fmt(x: float, nd: int) -> str:
    return f"{x:.{nd}f}"


def check_no_data(files):
    bad = [f for f in files if f.startswith("data/") or f.endswith(".zip") or "subjective" in f.lower()]
    return not bad, "no data files" if not bad else f"tracked data files: {bad}"


def check_privacy(files):
    hits = []
    for f in files:
        p = ROOT / f
        if p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        found = set(ID_PATTERN.findall(p.read_text(encoding="utf-8", errors="ignore"))) - ALLOWED_FAKE_IDS
        if found:
            hits.append(f)
    return not hits, "no player identifiers found" if not hits else f"files containing identifiers: {hits}"


def check_required_files(files):
    need = ["README.md", "DATA.md", "THIRD_PARTY.md", "analysis_plan.md", "AGENTS.md", "docs/results.md",
            "results/real/summary.json", "results/real/tables/s4_ladder_metrics.csv", "results/real/run_log.jsonl"]
    missing = [n for n in need if n not in files]
    return not missing, "required files present" if not missing else f"missing: {missing}"


ICC_LABELS = {"Mood": "mood", "Stress": "stress", "Readiness": "readiness", "Soreness": "soreness",
              "Fatigue": "fatigue", "Sleep quality": "sleep_quality", "Sleep duration": "sleep_duration"}


def _table_rows(text: str, first_cell_prefix: str) -> dict[str, list[str]]:
    rows = {}
    for line in text.splitlines():
        if line.startswith("|") and line.split("|")[1].strip().startswith(first_cell_prefix):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows[cells[0]] = cells[1:]
    return rows


def _first_number(cell: str) -> str:
    m = re.search(r"-?\d+\.\d+", cell.replace("−", "-"))
    return m.group(0) if m else ""


def check_numbers():
    """Compare the headline tables in docs/results.md cell by cell with the result tables."""
    import pandas as pd

    text = (ROOT / "docs/results.md").read_text(encoding="utf-8")
    res = ROOT / "results/real"
    problems, n = [], 0

    # S4 table: | Vx label | 7-day mean | ridge [ci] | hgb [ci] |
    met = pd.read_csv(res / "tables/s4_ladder_metrics.csv").set_index(["scheme", "method"])["skill_vs_persistence"]
    s4_start = text.index("## 5. S4")
    s4_table = text[s4_start:text.index("### Hypotheses", s4_start)]
    for label, cells in _table_rows(s4_table, "V").items():
        scheme = label.split()[0]
        if scheme not in {"V1", "V2", "V3", "V4", "V5", "V6"} or len(cells) < 3:
            continue
        for cell, method in zip(cells[:3], ("B3_lag_mean", "M1_ridge", "M2_hgb")):
            if cell in ("—", "-", "") or (scheme, method) not in met.index:
                continue
            n += 1
            if _first_number(cell) != fmt(met[(scheme, method)], 3):
                problems.append(f"S4 {scheme} {method}: document {_first_number(cell)}, table {fmt(met[(scheme, method)], 3)}")

    # ICC table: | Item | ICC |
    icc = pd.read_csv(res / "tables/s3_icc.csv").set_index("item")["icc1"]
    for label, cells in _table_rows(text, "").items():
        if label in ICC_LABELS and cells and re.fullmatch(r"0\.\d\d", cells[0]):
            n += 1
            if cells[0] != fmt(icc[ICC_LABELS[label]], 2):
                problems.append(f"ICC {label}: document {cells[0]}, table {fmt(icc[ICC_LABELS[label]], 2)}")

    # single headline numbers
    summary = json.loads((res / "summary.json").read_text(encoding="utf-8"))
    stress = summary["S1"]["items"]["stress"]["share_within_sd_lt_0.25"]
    for name, val in (("S1 stress share SD<0.25", f"**{round(100 * stress)}%**"),
                      ("S2 coefficient", f"**+{fmt(summary['S2']['coef_log_load_prev'], 3)}**")):
        n += 1
        if val not in text:
            problems.append(f"{name}: '{val}' not found in the document")
    # S5 table: | Vx | Group | players | rows | MAE B2 | MAE B3 | M2 vs B3 [ci] |
    s5_path = res / "tables/s5_by_group.csv"
    if s5_path.exists():
        s5 = pd.read_csv(s5_path).set_index(["scheme", "group"])
        s5_start = text.index("## 6. S5")
        s5_text = text[s5_start:text.index("### Expectations", s5_start)]
        names = {"Low": "low", "Middle": "mid", "High": "high"}
        for line in s5_text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 7 and cells[0] in {"V4", "V5"} and cells[1] in names:
                row = s5.loc[(cells[0], names[cells[1]])]
                expected = [str(int(row["n_players"])), f"{int(row['n_test']):,}", fmt(row["mae_B2_persistence"], 3),
                            fmt(row["mae_B3_lag_mean"], 3), f"{fmt(row['skill_M2_vs_B3'], 3)} [{fmt(row['skill_M2_vs_B3_lo'], 3)}, {fmt(row['skill_M2_vs_B3_hi'], 3)}]"]
                for got, want in zip(cells[2:], expected):
                    n += 1
                    if got.replace("−", "-") != want:
                        problems.append(f"S5 {cells[0]} {cells[1]}: document {got}, table {want}")
        contrast = pd.read_csv(res / "tables/s5_contrast.csv").set_index("scheme")
        for scheme in ("V4", "V5"):
            c = contrast.loc[scheme]
            want = f"**{fmt(c['skill_M2_vs_B3_low_minus_high'], 3)}** [{fmt(c['ci_lo'], 3)}, {fmt(c['ci_hi'], 3)}] under {scheme}"
            n += 1
            if want not in s5_text.replace("−", "-"):
                problems.append(f"S5 contrast {scheme}: '{want}' not found")
    return not problems, f"{n} numbers match the result tables" if not problems else "; ".join(problems)


def check_tests():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["?"])[-1]
    return r.returncode == 0, last


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-tests", action="store_true")
    args = ap.parse_args()
    files = tracked_files()
    checks = [("No data in repository", lambda: check_no_data(files)),
              ("Privacy scan", lambda: check_privacy(files)),
              ("Required files", lambda: check_required_files(files)),
              ("Numbers in results.md", check_numbers)]
    if not args.no_tests:
        checks.append(("Tests", check_tests))
    ok_all = True
    for name, fn in checks:
        try:
            ok, detail = fn()
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        ok_all &= ok
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print("\nRESULT:", "ready to publish" if ok_all else "fix before publishing")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
