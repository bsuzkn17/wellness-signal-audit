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
    full = pd.read_csv(res / "tables/s4_ladder_metrics.csv").set_index(["scheme", "method"])
    met = full["skill_vs_persistence"]
    n_s4 = 0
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
            n_s4 += 1
            r = full.loc[(scheme, method)]
            want = f"{fmt(r['skill_vs_persistence'], 3)} [{fmt(r['skill_ci_lo'], 3)}, {fmt(r['skill_ci_hi'], 3)}]"
            if cell.replace("−", "-") != want:
                problems.append(f"S4 {scheme} {method}: document '{cell}', table '{want}'")
    if n_s4 != 17:
        problems.append(f"S4 table: expected 17 cells, found {n_s4}")

    # ICC table: | Item | ICC |
    icc = pd.read_csv(res / "tables/s3_icc.csv").set_index("item")["icc1"]
    n_icc = 0
    for label, cells in _table_rows(text, "").items():
        if label in ICC_LABELS and cells and re.fullmatch(r"0\.\d\d", cells[0]):
            n += 1
            n_icc += 1
            if cells[0] != fmt(icc[ICC_LABELS[label]], 2):
                problems.append(f"ICC {label}: document {cells[0]}, table {fmt(icc[ICC_LABELS[label]], 2)}")

    if n_icc != 7:
        problems.append(f"ICC table: expected 7 rows, found {n_icc}")

    # single headline numbers
    summary = json.loads((res / "summary.json").read_text(encoding="utf-8"))
    stress = summary["S1"]["items"]["stress"]["share_within_sd_lt_0.25"]
    for name, val in (("S1 stress share SD<0.25", f"**{round(100 * stress)}%**"),
                      ("S2 coefficient", f"**+{fmt(summary['S2']['coef_log_load_prev'], 3)}**")):
        n += 1
        if val not in text:
            problems.append(f"{name}: '{val}' not found in the document")
    # leak demonstration table: | Vx label | train-only | leaky |
    demo_start = text.index("### A leak is visible only under the right scheme")
    demo = text[demo_start:text.index("### Null test", demo_start)]
    n_demo = 0
    for label, cells in _table_rows(demo, "V").items():
        scheme = label.split()[0]
        for cell, method in zip(cells[:2], ("X_ridge_playerenc_trainonly", "X_ridge_playerenc_allrows")):
            n += 1
            n_demo += 1
            if _first_number(cell) != fmt(met[(scheme, method)], 3):
                problems.append(f"leak demo {scheme} {method}: document {_first_number(cell)}, table {fmt(met[(scheme, method)], 3)}")

    # null test maximum and the D1 positive control
    null = pd.read_csv(res / "tables/s4_shuffled_target_check.csv").set_index("scheme")
    for val in (f"at most {fmt(null['skill_ridge_vs_global_mean'].max(), 4)}",
                f"skill {fmt(null.loc['V1', 'control_skill_encoding_allrows'], 4)} versus {fmt(null.loc['V1', 'control_skill_encoding_trainonly'], 4)}"):
        n += 1
        if val not in text:
            problems.append(f"null test: '{val}' not found in the document")

    # every expected table must have been found (guards against silent parsing failures)
    if n_demo != 6:
        problems.append(f"leak demonstration table: expected 6 numbers, found {n_demo}")

    # S5 table: | Vx | Group | players | rows | MAE B2 | MAE B3 | M2 vs B3 [ci] |
    s5_path = res / "tables/s5_by_group.csv"
    if not s5_path.exists():
        problems.append("missing results/real/tables/s5_by_group.csv")
    else:
        s5 = pd.read_csv(s5_path).set_index(["scheme", "group"])
        s5_start = text.index("## 6. S5")
        s5_text = text[s5_start:text.index("### Expectations", s5_start)]
        names = {"Low": "low", "Middle": "mid", "High": "high"}
        n_s5_rows = 0
        for line in s5_text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 7 and cells[0] in {"V4", "V5"} and cells[1] in names:
                row = s5.loc[(cells[0], names[cells[1]])]
                n_s5_rows += 1
                expected = [str(int(row["n_players"])), f"{int(row['n_test']):,}", fmt(row["mae_B2_persistence"], 3),
                            fmt(row["mae_B3_lag_mean"], 3), f"{fmt(row['skill_M2_vs_B3'], 3)} [{fmt(row['skill_M2_vs_B3_lo'], 3)}, {fmt(row['skill_M2_vs_B3_hi'], 3)}]"]
                for got, want in zip(cells[2:], expected):
                    n += 1
                    if got.replace("−", "-") != want:
                        problems.append(f"S5 {cells[0]} {cells[1]}: document {got}, table {want}")
        if n_s5_rows != 6:
            problems.append(f"S5 table: expected 6 rows, found {n_s5_rows}")
        contrast = pd.read_csv(res / "tables/s5_contrast.csv").set_index("scheme")
        for scheme in ("V4", "V5"):
            c = contrast.loc[scheme]
            want = f"**{fmt(c['skill_M2_vs_B3_low_minus_high'], 3)}** [{fmt(c['ci_lo'], 3)}, {fmt(c['ci_hi'], 3)}] under {scheme}"
            n += 1
            if want not in s5_text.replace("−", "-"):
                problems.append(f"S5 contrast {scheme}: '{want}' not found")
    return not problems, f"{n} numbers match the result tables" if not problems else "; ".join(problems)


# Optional minus sign (U+2212 or "-") when it is not part of a word such as "7-day" or "1e-10".
NUMBER_RE = re.compile(r"(?:(?<![\w.])[\u2212-])?\d+(?:[.,]\d+)*(?:\u2013\d+(?:\.\d+)?)?%?")


def _number_in(token: str, text: str) -> bool:
    """True if `token` occurs in `text` as a whole number: not inside a longer number and with the same sign."""
    pattern = r"(?<![\d.,\u2212-])" + re.escape(token) + r"(?![\d]|[.,]\d)"
    return re.search(pattern, text) is not None


def key_findings_section(readme_text: str) -> str | None:
    """Body of the README '## Key findings' section, or None if the heading is absent."""
    m = re.search(r"^## Key findings[^\n]*\n(.*?)(?=^## |\Z)", readme_text, re.S | re.M)
    return m.group(1) if m else None


def key_findings_line_offset(readme_text: str) -> int:
    """Number of README lines before the first line of the '## Key findings' body (0 if absent)."""
    m = re.search(r"^## Key findings[^\n]*\n(.*?)(?=^## |\Z)", readme_text, re.S | re.M)
    return readme_text.count("\n", 0, m.start(1)) if m else 0


def readme_numbers_missing(readme_text: str, results_text: str) -> list[str]:
    """Numbers in the README '## Key findings' section that do not appear in results.md as whole, signed numbers."""
    section = re.sub(r"<!--.*?-->", "", key_findings_section(readme_text) or "", flags=re.S)
    results_text = re.sub(r"<!--.*?-->", "", results_text, flags=re.S)
    missing: list[str] = []
    for tok in NUMBER_RE.findall(section):
        if re.fullmatch(r"\d", tok):
            continue
        if not _number_in(tok, results_text) and tok not in missing:
            missing.append(tok)
    return missing


def check_readme_numbers():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    results = (ROOT / "docs/results.md").read_text(encoding="utf-8")
    if key_findings_section(readme) is None:
        return False, "README has no '## Key findings' section"
    missing = readme_numbers_missing(readme, results)
    return not missing, "all key-finding numbers appear in results.md" if not missing else f"not in results.md: {missing}"


def results_key_findings_section(results_text: str) -> str | None:
    """Body of the results.md '## 0. Key findings' section, or None if the heading is absent."""
    m = re.search(r"^## 0\. Key findings[^\n]*\n(.*?)(?=^## |\Z)", results_text, re.S | re.M)
    return m.group(1) if m else None


def results_key_findings_line_offset(results_text: str) -> int:
    """Number of results.md lines before the first line of the '## 0. Key findings' body (0 if absent)."""
    m = re.search(r"^## 0\. Key findings[^\n]*\n(.*?)(?=^## |\Z)", results_text, re.S | re.M)
    return results_text.count("\n", 0, m.start(1)) if m else 0


def _keyed_section_check(section: str, line_offset: int, allowlist: dict[str, str], doc: str,
                         extra_problems: tuple[str, ...] = ()) -> tuple[bool, str]:
    """Shared body of the keyed-number checks: every number in `section` is keyed or exempt with a reason."""
    from wsa.keyed import check_text
    from wsa.registry import build_registry

    report = check_text(section, build_registry(ROOT / "results/real"), allowlist, line_offset=line_offset)
    if report.ok and not extra_problems:
        detail = f"{report.verified} keyed numbers verified, {len(report.ignored)} exempt with reason"
        if report.ignored:
            detail += ": " + "; ".join(f"{i.token} ({i.reason})" for i in report.ignored)
        return True, detail
    problems = ([f"mismatch: {m}" for m in report.mismatches] + [f"unknown key: {k}" for k in report.unknown_keys]
                + [f"unkeyed number {t} ({doc} line {n})" for t, n in zip(report.unkeyed, report.unkeyed_lines)]
                + [f"annotation error: {e}" for e in report.errors] + list(extra_problems))
    if report.ok:
        return False, "; ".join(problems)
    hint = "key it as NUMBER<!--v:KEY:FORMAT--> or exempt it with <!--v-ignore: reason--> (AGENTS.md rule 15)"
    return False, "; ".join(problems) + "\n    " + hint


def check_keyed_readme():
    """Every number in the README key findings is keyed to a committed result (or exempt with a reason)."""
    from wsa.keyed import README_ALLOWLIST

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = key_findings_section(readme)
    if section is None:
        return False, "README has no '## Key findings' section"
    return _keyed_section_check(section, key_findings_line_offset(readme), README_ALLOWLIST, "README")


RESULTS_SAME_VALUE_PAIRS = (
    ("derived.s5.v4.hgb.contrast_low_minus_high", "derived.s5.v5.hgb.contrast_low_minus_high", ".3f",
     "S5 contrast, 'under both schemes' in results.md section 0"),
)


PAIR_FIX_SUFFIX = (" (the two values now differ: key both numbers separately and remove the pair "
                   "from RESULTS_SAME_VALUE_PAIRS in scripts/prepublish_check.py)")
PAIR_MISSING_SUFFIX = " (a key was renamed or a result is missing: re-run the analysis to restore the result, or update the key names in RESULTS_SAME_VALUE_PAIRS in scripts/prepublish_check.py)"


def same_value_pair_problems(registry, pairs) -> list[str]:
    """Problems for sentences that quote one number for two keys: a missing key or differing formatted values."""
    from wsa.keyed import format_value

    problems = []
    for k1, k2, spec, sentence in pairs:
        missing = [k for k in (k1, k2) if k not in registry]
        if missing:
            problems += [f"same-value pair: {k} missing from registry{PAIR_MISSING_SUFFIX}" for k in missing]
            continue
        v1, v2 = format_value(registry[k1], spec), format_value(registry[k2], spec)
        if v1 != v2:
            problems.append(f"same-value pair ({sentence}): {k1} gives {v1!r} but {k2} gives {v2!r}{PAIR_FIX_SUFFIX}")
    return problems


def check_keyed_results():
    """Every number in results.md section 0 is keyed to a committed result (or exempt with a reason)."""
    from wsa.keyed import RESULTS_KEY_FINDINGS_ALLOWLIST

    results = (ROOT / "docs/results.md").read_text(encoding="utf-8")
    section = results_key_findings_section(results)
    if section is None:
        return False, "results.md has no '## 0. Key findings' section"
    from wsa.registry import build_registry

    pair = same_value_pair_problems(build_registry(ROOT / "results/real"), RESULTS_SAME_VALUE_PAIRS)
    return _keyed_section_check(section, results_key_findings_line_offset(results),
                                RESULTS_KEY_FINDINGS_ALLOWLIST, "results.md", tuple(pair))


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
              ("Numbers in results.md", check_numbers),
              ("Numbers in README key findings", check_readme_numbers),
              ("Keyed numbers in README key findings", check_keyed_readme),
              ("Keyed numbers in results.md key findings", check_keyed_results)]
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
