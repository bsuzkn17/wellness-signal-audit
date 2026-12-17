"""Edge behaviour of the keyed check (A1/A2)."""

from wsa.keyed import (
    KeyedNumber,
    _shorthand_position_ok,
    check_text,
    format_value,
    matches,
    unkeyed_numbers_with_lines,
)


def test_check_text_inf_and_nan_with_integer_format_go_to_errors():
    for bad in (float("inf"), float("nan")):
        rep = check_text("5<!--v:a:d-->", {"a": bad}, {})
        assert rep.ok is False, bad
        assert len(rep.errors) == 1, bad
        assert rep.mismatches == [], bad
        assert rep.verified == 0, bad


def test_inf_with_percent_format_is_a_mismatch():
    rep = check_text("5%<!--v:a:.1%-->", {"a": float("inf")}, {})
    assert rep.ok is False
    assert rep.errors == []
    assert len(rep.mismatches) == 1
    assert rep.verified == 0


def test_negative_zero_formats_with_sign():
    assert format_value(-0.0, ".2f") == "-0.00"
    assert matches("\u22120.00", -0.0, ".2f") is True
    assert matches("0.00", -0.0, ".2f") is False


def test_ascii_hyphen_range_leaves_start_unkeyed():
    assert check_text("3-5<!--v-ignore: r-->", {}, {}).unkeyed == ["3"]


def test_en_dash_range_ignored_whole():
    rep = check_text("3\u20135<!--v-ignore: r-->", {}, {})
    assert rep.ok
    assert rep.ignored[0].token == "3\u20135"


def test_line_offset_shifts_parse_errors():
    rep = check_text("x\n31% <!--v:k:.0%-->", {}, {}, line_offset=5)
    assert rep.errors == ["comment must follow the number directly (line 7)"]
    rep = check_text("5%<!--v-ignore: a -- b-->", {}, {}, line_offset=5)
    assert len(rep.errors) == 1
    assert rep.errors[0].endswith("(line 6)")
    assert "--" in rep.errors[0]


def test_unkeyed_lines_survive_multiline_comment():
    text = "<!-- a\nb -->\n7 and\n`c`\n8"
    assert unkeyed_numbers_with_lines(text, {}) == [("7", 3), ("8", 5)]


def test_shorthand_position_fails_closed_for_unset_positions():
    k = KeyedNumber("5", "k", ".0%", 1)
    assert _shorthand_position_ok("x 5 y", k) is False
    # re.match clamps a negative pos to 0, so without the guard a text that starts
    # with a range-end shape would be accepted.
    assert _shorthand_position_ok("\u20134% x", k) is False
