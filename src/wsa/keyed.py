"""Keyed-number annotations: parse ``NUMBER<!--v:KEY:FORMAT-->`` and compare.

A number in a document is tied to one named quantity by a comment that follows
it directly. The comparison is exact string equality between the document token
and the formatted value, after minus normalisation. No numeric tolerance.

Ignore marker: ``NUMBER_OR_RANGE<!--v-ignore: REASON-->`` with a non-empty reason.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_NUM = r"[\u2212-]?\d[\d,]*(?:\.\d+)?%?"

KEYED_RE = re.compile(
    rf"(?<![\w.])({_NUM})<!--v:([A-Za-z0-9_.]+):([^>]*?)-->"
)
IGNORE_RE = re.compile(
    rf"(?<![\w.])({_NUM}(?:\u2013{_NUM})?)<!--v-ignore:(.*?)-->"
)
_MARKER_RE = re.compile(r"<!--v(?::|-ignore:)")
_SPACED_MARKER_RE = re.compile(r"<!--\s+v(?::|-ignore:)")
_SPACED_RE = re.compile(r"\d%?\s+$")

_INT_TOL = 1e-9
_RANGE_START_AFTER_RE = re.compile(r"[ \t]?\u2013[ \t]?[\u2212\-]?\d[\d,]*(?:\.\d+)?%")
_BOUND = r"[\u2212\-]?\d[\d,]*(?:\.\d+)?%?(?:<!--v[^>]*-->)?"
_LOWER_AFTER_RE = re.compile(r"\s*,\s*" + _BOUND + r"\s*[\])]")
_UPPER_AFTER_RE = re.compile(r"\s*[\])]")
_UPPER_BEFORE_RE = re.compile(r"[\[(]\s*" + _BOUND + r"\s*,\s*$")


@dataclass(frozen=True)
class KeyedNumber:
    token: str
    key: str
    spec: str
    line: int
    end: int = -1
    start: int = -1


def _shorthand_position_ok(text: str, k: KeyedNumber) -> bool:
    """True if the bare number ``k`` stands where the percent shorthand is allowed.

    Range start: an en dash (one optional space each side) and a number with % follow.
    Unset positions (``start`` or ``end`` < 0) fail closed.
    Interval lower bound: ``[`` or ``(`` precedes; ``, number`` and then ``]`` or ``)`` follow.
    Interval upper bound: ``[`` or ``(`` and ``number ,`` precede; ``]`` or ``)`` follows.
    Either bound therefore needs a closed interval of exactly two numbers.
    "Precedes" is measured from ``k.start`` (before any sign), "follows" from ``k.end``.
    """
    if k.start < 0 or k.end < 0:
        return False
    if _RANGE_START_AFTER_RE.match(text, k.end):
        return True
    before = text[:k.start].rstrip()
    if before.endswith(("[", "(")) and _LOWER_AFTER_RE.match(text, k.end):
        return True
    return (bool(_UPPER_BEFORE_RE.search(text[:k.start]))
            and bool(_UPPER_AFTER_RE.match(text, k.end)))


@dataclass(frozen=True)
class IgnoredNumber:
    token: str
    reason: str
    line: int


def _line_of(text: str, pos: int) -> int:
    return 1 + text.count("\n", 0, pos)


def _dash_error(line: int) -> str:
    return (f"'--' inside an annotation body can render the comment as visible text; "
            f"remove it (line {line})")


def parse_annotations(
    text: str,
) -> tuple[list[KeyedNumber], list[IgnoredNumber], list[str]]:
    """Return (keyed numbers, ignored numbers, error messages)."""
    keyed: list[KeyedNumber] = []
    ignored: list[IgnoredNumber] = []
    errors: list[str] = []
    consumed: list[tuple[int, int]] = []

    for m in KEYED_RE.finditer(text):
        consumed.append(m.span())
        keyed.append(KeyedNumber(m.group(1), m.group(2), m.group(3),
                                 _line_of(text, m.start()), m.end(), m.start(1)))
        if "--" in m.group(3) or m.group(3).endswith("-"):
            errors.append(_dash_error(_line_of(text, m.start())))

    for m in IGNORE_RE.finditer(text):
        consumed.append(m.span())
        line = _line_of(text, m.start())
        reason = m.group(2).strip()
        if not reason:
            errors.append(f"ignore marker needs a non-empty reason (line {line})")
            continue
        ignored.append(IgnoredNumber(m.group(1), reason, line))
        if "--" in m.group(2) or m.group(2).endswith("-"):
            errors.append(_dash_error(line))

    for m in _SPACED_MARKER_RE.finditer(text):
        errors.append(
            f"annotation marker must start <!--v directly: no space after <!-- "
            f"(line {_line_of(text, m.start())})"
        )

    for m in _MARKER_RE.finditer(text):
        pos = m.start()
        if any(a <= pos < b for a, b in consumed):
            continue
        line = _line_of(text, pos)
        if _SPACED_RE.search(text[max(0, pos - 40):pos]):
            errors.append(f"comment must follow the number directly (line {line})")
        else:
            errors.append(
                f"malformed annotation: needs a number directly before it and, "
                f"for v:, KEY:FORMAT (line {line})"
            )
    return keyed, ignored, errors


def normalise_minus(s: str) -> str:
    return s.replace("\u2212", "-")


def format_value(value: float, spec: str) -> str:
    """Format ``value`` with a Python format spec.

    Integer specs (``d``, ``,d``) require a value within 1e-9 of an integer and
    format ``int(round(value))``; otherwise ValueError.
    """
    if spec.endswith("d"):
        if abs(value - round(value)) > _INT_TOL:
            raise ValueError(f"value {value!r} is not an integer; spec {spec!r}")
        return format(int(round(value)), spec)
    return format(value, spec)


def matches(token: str, value: float, spec: str) -> bool:
    """True if the document token equals the formatted value (exact string)."""
    expected = normalise_minus(format_value(value, spec))
    tok = normalise_minus(token)
    if spec.endswith("%") and not tok.endswith("%"):
        expected = expected[:-1]
    return tok == expected


# ---------------------------------------------------------------------------
# Coverage: numbers without an annotation
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9])(?!\d+-[A-Za-z])"
    r"(?:[\u2212-]?\d(?:[\d,]*\d)?(?:\.\d+)?|(?<![\d.])\.\d+)%?(?!\d|[.,]\d)"
)
_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_LINK_TARGET_RE = re.compile(r"\]\([^)]*\)")
_INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
_LIST_MARKER_RE = re.compile(r"^(\d{1,9})[.)](?=[ \t])")


def _space_keeping_newlines(span: str) -> str:
    return " " + "\n" * span.count("\n")


def _blank(text: str, pattern: "re.Pattern[str]") -> str:
    return pattern.sub(lambda m: _space_keeping_newlines(m.group(0)), text)


def _blank_list_markers(text: str) -> str:
    """Blank real ordered-list markers only (positions and newlines kept).

    A marker is exempt only when its line has no indentation and its number is 1
    (a list start) or one more than the previously exempted marker. Anything else
    (indented, mid-paragraph ``12.``, out-of-sequence) renders as visible text.
    """
    out = []
    prev: int | None = None
    for line in text.split("\n"):
        m = _LIST_MARKER_RE.match(line)
        if m:
            n = int(m.group(1))
            if n == 1 or (prev is not None and n == prev + 1):
                prev = n
                line = " " + line[m.end():]
        out.append(line)
    return "\n".join(out)


def unkeyed_numbers(text: str, allowlist: dict[str, str]) -> list[str]:
    """Number tokens in ``text`` that carry no annotation and are not allowlisted.

    Removed before scanning (each span becomes one space, newlines kept): keyed
    and ignored annotation spans, other HTML comments, markdown link/image
    targets, inline code, ordered-list markers, allowlisted phrases.
    """
    return [tok for tok, _ in unkeyed_numbers_with_lines(text, allowlist)]


def unkeyed_numbers_with_lines(
    text: str, allowlist: dict[str, str]
) -> list[tuple[str, int]]:
    """Like ``unkeyed_numbers`` but each token comes with its 1-based line in ``text``."""
    text = _blank(text, KEYED_RE)
    text = _blank(text, IGNORE_RE)
    text = _blank(text, _COMMENT_RE)
    text = _blank(text, _LINK_TARGET_RE)
    text = _blank(text, _INLINE_CODE_RE)
    text = _blank_list_markers(text)
    for phrase in allowlist:
        text = text.replace(phrase, _space_keeping_newlines(phrase))
    return [(m.group(0), _line_of(text, m.start())) for m in _TOKEN_RE.finditer(text)]


@dataclass
class KeyedReport:
    verified: int
    ignored: list[IgnoredNumber]
    mismatches: list[str]
    unknown_keys: list[str]
    unkeyed: list[str]
    errors: list[str]
    unkeyed_lines: list[int] = field(default_factory=list)
    """Line (in the checked text, plus ``line_offset``) of each entry of ``unkeyed``."""

    @property
    def ok(self) -> bool:
        return not (self.mismatches or self.unknown_keys or self.unkeyed or self.errors)


def _shift_lines(msg: str, offset: int) -> str:
    return re.sub(r"\(line (\d+)\)", lambda m: f"(line {int(m.group(1)) + offset})", msg)


def check_text(
    text: str,
    registry: dict[str, float],
    allowlist: dict[str, str],
    line_offset: int = 0,
) -> KeyedReport:
    """Verify every annotation in ``text`` against ``registry`` and find unkeyed numbers.

    ``line_offset`` is added to every reported line number (use the number of
    lines before ``text`` in the file it was cut from).
    """
    keyed, ignored, errors = parse_annotations(text)
    errors = [_shift_lines(e, line_offset) for e in errors]
    mismatches: list[str] = []
    unknown: list[str] = []
    verified = 0
    for k in keyed:
        if k.key not in registry:
            unknown.append(k.key)
            continue
        if (k.spec.endswith("%") and not k.token.endswith("%")
                and not _shorthand_position_ok(text, k)):
            errors.append(
                f"{k.key} (line {k.line + line_offset}): a number without % for a % format is allowed only as a range start, followed by an en dash (not a hyphen) and a number written with %, e.g. 2\u20134%, or as an interval bound, with [ or ( before the first number and ] or ) after the second; otherwise write it with %")
            continue
        try:
            expected = format_value(registry[k.key], k.spec)
            ok = matches(k.token, registry[k.key], k.spec)
        except (ValueError, OverflowError) as exc:
            errors.append(f"{k.key} (line {k.line + line_offset}): {exc}")
            continue
        if ok:
            verified += 1
        else:
            mismatches.append(
                f"{k.key} (line {k.line + line_offset}): text has {k.token!r}, "
                f"registry gives {expected!r} for spec {k.spec!r}"
            )
    pairs = unkeyed_numbers_with_lines(text, allowlist)
    return KeyedReport(verified, ignored, mismatches, unknown,
                       [t for t, _ in pairs], errors,
                       [n + line_offset for _, n in pairs])


README_ALLOWLIST: dict[str, str] = {
    "McLean et al. (2010)": "citation year",
    "Liu and Li, 2026": "citation year",
    "1 = worst to 5 = best": "scale anchors",
    'description of 3 as "normal"': "scale anchor",
    "the 1\u201310 scale": "scale range",
    "95% player-cluster bootstrap": "confidence level",
    "always answers 3": "scale value in an example, not a result",
}


RESULTS_KEY_FINDINGS_ALLOWLIST: dict[str, str] = {
    "Table 1 lists stress as 1\u201310": "the paper's table number and the range it states, not a result",
    "on a 1\u20135 scale": "response scale range",
    "the data are 1\u20135": "response scale range; the observed range is checked in the Day-1 Go/No-Go",
    "SD thresholds of 0.10 to 0.50": "analysis thresholds, a design choice",
    'anchored at 3 = "normal"': "scale anchor",
    "the 1\u201310 scale": "scale range",
}
