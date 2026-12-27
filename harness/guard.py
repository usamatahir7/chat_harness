"""Stops the chat model from stating figures that no finished job produced.

It covers codes (QX-1234), decimals and whole numbers of 100 or more. It cannot
recognise an invented name or word, such as a supplier.
"""

import re

FIGURE = re.compile(r"[A-Z]{2,}-\d+|\d[\d,]*(?:\.\d+)?")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")


def figures(text: str) -> list[str]:
    return [m.replace(",", "") for m in FIGURE.findall(text)]


def is_small(figure: str) -> bool:
    return figure.isdigit() and int(figure) < 100


def unsupported(sentence: str, known_text: str) -> list[str]:
    """Figures in the sentence that are neither in the known text nor worked out from it."""
    known = {_value(f) for f in figures(known_text)}
    said = [_value(f) for f in figures(sentence) if not is_small(f)]
    # Operands may be small ("3 x 41.20"), so take every number in the sentence.
    operands = {v for v in map(_value, figures(sentence)) if isinstance(v, float)}
    operands |= {v for v in known if isinstance(v, float)}
    return [str(v) for v in said if v not in known and not _worked_out(v, known, operands, sentence)]


def _value(figure: str):
    try:
        return float(figure)
    except ValueError:
        return figure


def _worked_out(value, known: set, operands: set, sentence: str) -> bool:
    """True for a unit conversion, or arithmetic whose working is shown in the sentence."""
    if not isinstance(value, float):
        return False
    shown = {v for v in map(_value, figures(sentence)) if isinstance(v, float)} - {value}
    sources = {v for v in shown if v in known}
    results = [v / unit for v in known if isinstance(v, float) for unit in (1000, 24)]
    results += [r for a in sources for b in shown for r in (a + b, a - b, b - a, a * b)]
    return any(abs(value - r) < 0.051 for r in results)
