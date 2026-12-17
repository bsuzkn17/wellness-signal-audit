import functools
import importlib.util
import math
from pathlib import Path

import pytest

from wsa.keyed import (
    README_ALLOWLIST,
    check_text,
    format_value,
    matches,
    parse_annotations,
    unkeyed_numbers,
)
from wsa.registry import build_registry


def test_parse_sentence_range_brackets_table_heading():
    text = ("On stress, 31%<!--v:a.b:.0%--> of players; 2<!--v:c:.0%-->\u20134%<!--v:d:.0%-->; "
            "(3.5%<!--v:e:.1%--> [\u22121.5<!--v:f:.1%-->, 7.9<!--v:g:.1%-->])\n"
            "| Mood | 0.42<!--v:h:.2f--> |\n## Heading with 49<!--v:i:d--> players\n"
            "**31%<!--v:a.b:.0%-->** and [31%<!--v:a.b:.0%-->](#x)")
    keyed, ignored, errors = parse_annotations(text)
    assert errors == []
    assert [(k.token, k.key) for k in keyed][:7] == [
        ("31%", "a.b"), ("2", "c"), ("4%", "d"), ("3.5%", "e"),
        ("\u22121.5", "f"), ("7.9", "g"), ("0.42", "h")]
    assert len(keyed) == 10
    assert keyed[0].line == 1 and keyed[7].line == 3


def test_parse_thousands_separator():
    keyed, _, errors = parse_annotations("17,008<!--v:k:,d--> days")
    assert errors == [] and keyed[0].token == "17,008"


def test_parse_ignore_marker_range_and_reason():
    _, ignored, errors = parse_annotations(
        "5.3\u20137.5%<!--v-ignore: reviewer check--> across seeds")
    assert errors == [] and ignored[0].token == "5.3\u20137.5%"
    assert ignored[0].reason == "reviewer check"


def test_parse_errors():
    for bad in ["31% <!--v:k:.0%-->", "word<!--v:k:.0%-->",
                "5%<!--v-ignore:  -->", "5%<!--v:k-->"]:
        assert parse_annotations(bad)[2], bad
    errs = parse_annotations("x\n31% <!--v:k:.0%-->")[2]
    assert any("comment must follow the number directly" in e and "line 2" in e
               for e in errs)


def test_format_and_match():
    assert format_value(0.30612, ".0%") == "31%"
    assert format_value(17008.0, ",d") == "17,008"
    assert matches("\u22121.5", -0.0147, ".1%")      # range shorthand: no % in doc
    assert matches("3.5", 0.0350, ".1%") and matches("8.9%", 0.0889, ".1%")
    assert matches("0.86", 0.8564, ".2f") and not matches("0.86", 0.3342, ".2f")
    assert not matches("1.5", -0.0147, ".1%")          # sign matters
    assert matches("17,008", 17008, ",d")
    assert matches("-17,008", -17008, ",d") and not matches("17008", 17008, ",d")


def test_check_text_does_not_mutate_registry():
    reg = {"a": 0.1}
    check_text("1<!--v:a:d-->", reg, {})
    assert reg == {"a": 0.1}


def test_integer_format_rejects_non_integer():
    with pytest.raises(ValueError):
        format_value(15.4, "d")


# ---- Task 2: coverage and full-text check ----
REG = {"a": 0.30612, "m": 0.12245, "n": 49.0}


def test_unkeyed_number_fails():
    assert unkeyed_numbers("stress 31% of players", {}) == ["31%"]


def test_identifiers_links_code_and_allowlist_ignored():
    text = ("S5 and V5 use a 7-day or 14-day mean ([fig](results/s4_ladder.png), "
            "`x=3`, e0362663) in McLean et al. (2010)")
    assert unkeyed_numbers(text, {"McLean et al. (2010)": "citation year"}) == []


def test_numbers_ending_in_letters_and_trailing_comma():
    assert unkeyed_numbers("a 2.5x gain on the 22nd day; answers 3, a", {}) == ["2.5", "22", "3"]


def test_check_text_wrong_quantity_and_unknown_key_and_duplicate():
    r = check_text("mood 31%<!--v:m:.0%--> and 49<!--v:n:d--> of 49<!--v:n:d--> and 3<!--v:zz:d-->", REG, {})
    assert not r.ok and len(r.mismatches) == 1 and r.unknown_keys == ["zz"] and r.verified == 2


def test_check_text_passes_when_all_keyed():
    r = check_text("stress 31%<!--v:a:.0%--> of 49<!--v:n:d-->; 5.3\u20137.5%<!--v-ignore: reviewer-->", REG, {})
    assert r.ok and r.verified == 2 and len(r.ignored) == 1


def test_check_text_value_error_goes_to_errors():
    r = check_text("x 12<!--v:a:d-->", REG, {})
    assert not r.ok and len(r.errors) == 1 and r.verified == 0


def test_readme_allowlist_entries():
    assert len(README_ALLOWLIST) == 7
    assert README_ALLOWLIST["always answers 3"].startswith("scale value")


_ROOT = Path(__file__).resolve().parents[1]
RES = _ROOT / "results" / "real"


def test_registry_summary_leaves_and_derived():
    r = build_registry(RES)
    assert r["S1.players_total"] == 50 and r["S1.players_eligible"] == 49
    assert abs(r["derived.s1.report_days"] - 17008) < 1e-9
    assert abs(r["derived.s1.stress.n_low_sd"] - 15) < 1e-9
    assert round(r["derived.s3.two_level.fatigue_soreness.r_between"], 2) == 0.86


def test_registry_s4_keys():
    r = build_registry(RES)
    assert f"{r['derived.s4.v5.hgb.skill_vs_7day']:.1%}" == "3.5%"
    assert f"{r['derived.s4.hgb.skill_vs_7day.max_v1_v5']:.1%}" == "8.9%"
    assert f"{r['derived.h1.same_rows.v1_v5.hgb.gain_other']:.1%}" == "3.3%"


def test_registry_has_no_nan():
    assert not any(isinstance(v, float) and math.isnan(v) for v in build_registry(RES).values())


# ---- Task 4: the real README, seeded mutations, and the pre-publication check ----

_spec = importlib.util.spec_from_file_location("prepublish_check", _ROOT / "scripts" / "prepublish_check.py")
prepublish_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepublish_check)

@functools.lru_cache(maxsize=1)
def _registry():
    return build_registry(RES)


def _section() -> str:
    return prepublish_check.key_findings_section((_ROOT / "README.md").read_text(encoding="utf-8"))


def _check(text: str):
    return check_text(text, _registry(), README_ALLOWLIST)


def test_real_readme_passes():
    report = _check(_section())
    assert report.ok, report


def _m_changed(s):
    assert "31%<!--v:" in s
    return s.replace("31%<!--v:", "30%<!--v:", 1)


def _m_wrong_quantity(s):
    return s.replace("S1.items.stress.share_within_sd_lt_0.25", "S1.items.mood.share_within_sd_lt_0.25", 1)


def _m_deleted_comment(s):
    return s.replace("<!--v:S1.players_eligible:d-->", "", 1)


def _m_unknown_key(s):
    return s.replace("S1.players_total", "S1.does_not_exist", 1)


def _m_new_number(s):
    return s + " Stress was 50 days."


@pytest.mark.parametrize("mutate, field, expected", [
    (_m_changed, "mismatches", 1),
    (_m_wrong_quantity, "mismatches", 1),
    (_m_deleted_comment, "unkeyed", ["49"]),
    (_m_unknown_key, "unknown_keys", ["S1.does_not_exist"]),
    (_m_new_number, "unkeyed", ["50"]),
], ids=["changed-number", "wrong-quantity", "deleted-comment", "unknown-key", "new-unkeyed-number"])
def test_seeded_mutations_fail(mutate, field, expected):
    base = _section()
    assert _check(base).ok
    mutated = mutate(base)
    assert mutated != base
    report = _check(mutated)
    assert not report.ok
    got = getattr(report, field)
    if isinstance(expected, int):
        assert len(got) == expected
    else:
        assert got == expected


def test_old_check_ignores_comment_digits():
    text = "## Key findings\n- 31%<!--v:S1.items.stress.share_within_sd_lt_0.25:.0%-->\n"
    assert prepublish_check.readme_numbers_missing(text, "31%") == []


def test_check_keyed_readme_reports_counts():
    ok, detail = prepublish_check.check_keyed_readme()
    assert ok, detail
    assert detail.startswith("25 keyed numbers verified, 1 exempt with reason")
