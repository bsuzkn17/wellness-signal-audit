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


def tr(x: float, nd: int) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def check_no_data(files):
    bad = [f for f in files if f.startswith("data/") or f.endswith(".zip") or "subjective" in f.lower()]
    return not bad, f"veri dosyası yok" if not bad else f"izlenen veri dosyaları: {bad}"


def check_privacy(files):
    hits = []
    for f in files:
        p = ROOT / f
        if p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        found = set(ID_PATTERN.findall(p.read_text(encoding="utf-8", errors="ignore"))) - ALLOWED_FAKE_IDS
        if found:
            hits.append(f)
    return not hits, "oyuncu kimliği bulunmadı" if not hits else f"kimlik içeren dosyalar: {hits}"


def check_required_files(files):
    need = ["README.md", "DATA.md", "THIRD_PARTY.md", "analysis_plan.md", "AGENTS.md", "docs/sonuclar.md",
            "results/real/summary.json", "results/real/tables/s4_ladder_metrics.csv", "results/real/run_log.jsonl"]
    missing = [n for n in need if n not in files]
    return not missing, "gerekli dosyalar var" if not missing else f"eksik: {missing}"


ICC_LABELS = {"Ruh hali": "mood", "Stres": "stress", "Hazırlık": "readiness", "Kas ağrısı": "soreness",
              "Yorgunluk": "fatigue", "Uyku kalitesi": "sleep_quality", "Uyku süresi": "sleep_duration"}


def _table_rows(text: str, first_cell_prefix: str) -> dict[str, list[str]]:
    rows = {}
    for line in text.splitlines():
        if line.startswith("|") and line.split("|")[1].strip().startswith(first_cell_prefix):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows[cells[0]] = cells[1:]
    return rows


def _first_number(cell: str) -> str:
    m = re.search(r"-?\d+,\d+", cell.replace("−", "-"))
    return m.group(0) if m else ""


def check_numbers():
    """Compare the headline tables in docs/sonuclar.md cell by cell with the result tables."""
    import pandas as pd

    text = (ROOT / "docs/sonuclar.md").read_text(encoding="utf-8")
    res = ROOT / "results/real"
    problems, n = [], 0

    # S4 table: | Vx label | 7-day mean | ridge [ci] | hgb [ci] |
    met = pd.read_csv(res / "tables/s4_ladder_metrics.csv").set_index(["scheme", "method"])["skill_vs_persistence"]
    s4_start = text.index("## 5. S4")
    s4_table = text[s4_start:text.index("### Hipotezler", s4_start)]
    for label, cells in _table_rows(s4_table, "V").items():
        scheme = label.split()[0]
        if scheme not in {"V1", "V2", "V3", "V4", "V5", "V6"} or len(cells) < 3:
            continue
        for cell, method in zip(cells[:3], ("B3_lag_mean", "M1_ridge", "M2_hgb")):
            if cell in ("—", "-", "") or (scheme, method) not in met.index:
                continue
            n += 1
            if _first_number(cell) != tr(met[(scheme, method)], 3):
                problems.append(f"S4 {scheme} {method}: belge {_first_number(cell)}, tablo {tr(met[(scheme, method)], 3)}")

    # ICC table: | Madde | ICC |
    icc = pd.read_csv(res / "tables/s3_icc.csv").set_index("item")["icc1"]
    for label, cells in _table_rows(text, "").items():
        if label in ICC_LABELS and cells and re.fullmatch(r"0,\d\d", cells[0]):
            n += 1
            if cells[0] != tr(icc[ICC_LABELS[label]], 2):
                problems.append(f"ICC {label}: belge {cells[0]}, tablo {tr(icc[ICC_LABELS[label]], 2)}")

    # single headline numbers
    summary = json.loads((res / "summary.json").read_text(encoding="utf-8"))
    stress = summary["S1"]["items"]["stress"]["share_within_sd_lt_0.25"]
    for name, val in (("S1 stres SS<0,25 payı", f"**%{round(100 * stress)}**"),
                      ("S2 katsayı", f"**+{tr(summary['S2']['coef_log_load_prev'], 3)}**")):
        n += 1
        if val not in text:
            problems.append(f"{name}: belgede '{val}' yok")
    return not problems, f"{n} sayı tablo hücresiyle eşleşti" if not problems else "; ".join(problems)


def check_tests():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["?"])[-1]
    return r.returncode == 0, last


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-tests", action="store_true")
    args = ap.parse_args()
    files = tracked_files()
    checks = [("Veri depoda değil", lambda: check_no_data(files)),
              ("Gizlilik taraması", lambda: check_privacy(files)),
              ("Gerekli dosyalar", lambda: check_required_files(files)),
              ("Belgedeki sayılar", check_numbers)]
    if not args.no_tests:
        checks.append(("Testler", check_tests))
    ok_all = True
    for name, fn in checks:
        try:
            ok, detail = fn()
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        ok_all &= ok
        print(f"[{'GEÇTİ' if ok else 'KALDI'}] {name}: {detail}")
    print("\nSONUÇ:", "yayına hazır" if ok_all else "yayından önce düzeltilmeli")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
