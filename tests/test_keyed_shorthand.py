"""Where a bare number (no ``%``) may stand for a ``%`` format (shorthand grammar v2).

Accepted positions: a range start (en dash, optionally spaced, then a number written with %),
an interval lower bound (``[`` or ``(`` before, ``, number`` after) and an
interval upper bound (``,`` before, ``]`` or ``)`` after). Everything else must
be written with ``%``.
"""

import pytest

from wsa.keyed import check_text

_MSG = ("a number without % for a % format is allowed only as a range start, "
        "followed by an en dash (not a hyphen) and a number written with %, e.g. "
        "2\u20134%, or as an interval bound, with [ or ( before the first number and "
        "] or ) after the second; otherwise write it with %")

_FRAGMENTS = ("a number without % for a % format", "otherwise write it with %")

_LOHI = {"lo": -0.015, "hi": 0.079}

ACCEPT = [
    ("2<!--v:a:.0%-->\u20134%<!--v:b:.0%-->", {"a": 0.02, "b": 0.04}),
    ("[\u22121.5<!--v:lo:.1%-->, 7.9<!--v:hi:.1%-->]", _LOHI),
    ("3.5<!--v:mn:.1%-->\u20138.9%<!--v:mx:.1%-->", {"mn": 0.035, "mx": 0.089}),
    ("2<!--v:a:.0%--> \u2013 4%<!--v:b:.0%-->", {"a": 0.02, "b": 0.04}),
    ("[\u22121.5<!--v:lo:.1%--> , 7.9<!--v:hi:.1%-->]", _LOHI),
    ("(\u22121.5<!--v:lo:.1%-->, 7.9<!--v:hi:.1%-->)", _LOHI),
    ("[\u22121.5<!--v:lo:.1%-->,\n7.9<!--v:hi:.1%-->]", _LOHI),
    ("[ \u22121.5<!--v:lo:.1%-->, 7.9<!--v:hi:.1%--> ]", _LOHI),
]

REJECT = [
    "Share 31<!--v:k:.0%--> players",
    "31<!--v:k:.0%--> of 49 \u2013 x",
    "31<!--v:k:.0%-->, 15 players",
    "31<!--v:k:.0%-->\u2013a",
    "[31<!--v:k:.0%-->](#x)",
    "2<!--v:k:.0%--> to 4%",
    "31<!--v:k:.0%-->, x",
    "31<!--v:k:.0%-->",
    "Of 49 players, 31<!--v:k:.0%--> answered",
    "x, 31<!--v:k:.0%-->",
    "(31<!--v:k:.0%-->, see below)",
    "2<!--v:k:.0%-->  \u2013 4%",
]


@pytest.mark.parametrize("text,reg", ACCEPT)
def test_shorthand_allowed_in_ranges_and_intervals(text, reg):
    r = check_text(text, reg, {})
    assert r.ok is True, (text, r)
    assert r.verified == len(reg), (text, r)


@pytest.mark.parametrize("text", REJECT)
def test_shorthand_rejected_outside_ranges(text):
    r = check_text(text, {"k": 0.31}, {})
    assert r.ok is False, text
    assert r.verified == 0, text
    assert len(r.errors) == 1, (text, r.errors)
    for frag in _FRAGMENTS:
        assert frag in r.errors[0], (text, r.errors)


def test_shorthand_error_names_key_and_shifted_line():
    r = check_text("a\nShare 31<!--v:k:.0%--> players", {"k": 0.31}, {}, line_offset=10)
    assert r.errors == [f"k (line 12): {_MSG}"]
    r = check_text("Share 31<!--v:k:.0%--> players", {"k": 0.31}, {}, line_offset=10)
    assert r.errors[0].startswith("k (line 11): ")


def test_percent_token_unaffected():
    assert check_text("Share 31%<!--v:k:.0%--> x", {"k": 0.31}, {}).ok is True


def test_range_end_without_percent_is_rejected():
    cases = [
        ("31<!--v:a:.0%-->\u201315<!--v:n:d--> players", {"a": 0.31, "n": 15}, "a"),
        ("2<!--v:k:.0%-->\u20134<!--v-ignore: r-->", {"k": 0.02}, "k"),
        ("2<!--v:k:.0%-->\u20134 players", {"k": 0.02}, "k"),
    ]
    for text, reg, key in cases:
        r = check_text(text, reg, {})
        shorthand = [e for e in r.errors if _FRAGMENTS[0] in e]
        assert len(shorthand) == 1, text
        assert shorthand[0].startswith(key + " "), text
        assert r.mismatches == [], text


def test_range_end_with_percent_still_accepted():
    for text, reg in [
        ("2<!--v:a:.0%-->\u20134%<!--v:b:.0%-->", {"a": 0.02, "b": 0.04}),
        ("2<!--v:a:.0%--> \u2013 4%", {"a": 0.02}),
        ("3.5<!--v:mn:.1%-->\u20138.9%", {"mn": 0.035}),
    ]:
        r = check_text(text, reg, {})
        assert r.errors == [], text
        assert r.mismatches == [], text
        assert r.verified >= 1, text


_OPEN_INTERVALS = [
    "(31<!--v:k:.0%-->, 15<!--v:n:d--> players)",
    "(n = 50<!--v:N:d-->, 31<!--v:k:.0%-->)",
    "(of 50<!--v:N:d--> players, 31<!--v:k:.0%-->)",
]


@pytest.mark.parametrize("text", _OPEN_INTERVALS)
def test_interval_bound_needs_a_closed_two_number_interval(text):
    r = check_text(text, {"k": 0.31, "n": 15, "N": 50}, {})
    assert r.ok is False, text
    assert len(r.errors) == 1, (text, r.errors)
    assert r.errors[0].startswith("k (line 1): "), (text, r.errors)
    for frag in _FRAGMENTS:
        assert frag in r.errors[0], (text, r.errors)
