"""Keyed-number annotations: parse ``NUMBER<!--v:KEY:FORMAT-->`` and compare.

A number in a document is tied to one named quantity by a comment that follows
it directly. The comparison is exact string equality between the document token
and the formatted value, after minus normalisation. No numeric tolerance.

Ignore marker: ``NUMBER_OR_RANGE<!--v-ignore: REASON-->`` with a non-empty reason.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_NUM = r"[\u2212-]?\d[\d,]*(?:\.\d+)?%?"

KEYED_RE = re.compile(
    rf"(?<![\w.])({_NUM})<!--v:([A-Za-z0-9_.]+):([^>]*?)-->"
)
IGNORE_RE = re.compile(
    rf"(?<![\w.])({_NUM}(?:\u2013{_NUM})?)<!--v-ignore:(.*?)-->"
)
_MARKER_RE = re.compile(r"<!--v(?::|-ignore:)")
_SPACED_RE = re.compile(r"\d%?\s+$")

_INT_TOL = 1e-9


@dataclass(frozen=True)
class KeyedNumber:
    token: str
    key: str
    spec: str
    line: int


@dataclass(frozen=True)
class IgnoredNumber:
    token: str
    reason: str
    line: int


def _line_of(text: str, pos: int) -> int:
    return 1 + text.count("\n", 0, pos)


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
                                 _line_of(text, m.start())))

    for m in IGNORE_RE.finditer(text):
        consumed.append(m.span())
        line = _line_of(text, m.start())
        reason = m.group(2).strip()
        if not reason:
            errors.append(f"ignore marker needs a non-empty reason (line {line})")
            continue
        ignored.append(IgnoredNumber(m.group(1), reason, line))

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
