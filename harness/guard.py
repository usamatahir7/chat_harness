"""Stops the chat from stating figures that no finished job's tools returned.

It covers codes (QX-1234), decimals and whole numbers of 100 or more. It cannot
recognise an invented name or word, such as a supplier.
"""

import re

FIGURE = re.compile(r"[A-Z]{2,}-\d+|\d[\d,]*(?:\.\d+)?")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")


# Words that make a chat message about the catalogue. Without one, "1945" is just a year.
ABOUT_CATALOGUE = re.compile(
    r"\$|[A-Z]{2,}-\d|dollar|cost|pric|cheap|expensive|weigh|gram|\bkg|stock|lead time|warehouse|total"
    r"|guess|rough|estimate|job|lookup|part", re.I)


def figures(text: str) -> list[str]:
    return [m.replace(",", "") for m in FIGURE.findall(text)]


def is_small(figure: str) -> bool:
    return figure.isdigit() and int(figure) < 100


def unsupported(sentence: str, known_text: str, question: str = "") -> list[str]:
    """Figures in the sentence that are neither in the known text nor worked out from it.

    `question` is the message being answered. Its numbers count as shown working.
    """
    known = {_value(f) for f in figures(known_text)}
    said = [_value(f) for f in figures(sentence) if not is_small(f)]
    return [str(v) for v in said if v not in known and not _worked_out(v, known, f"{sentence} {question}")]


def _value(figure: str):
    try:
        return float(figure)
    except ValueError:
        return figure


def _worked_out(value, known: set, working: str) -> bool:
    """True for a unit conversion, or arithmetic whose operands are shown."""
    if not isinstance(value, float):
        return False
    rounding = 0.51 if value.is_integer() else 0.051
    if any(abs(value - v / unit) < rounding for v in known if isinstance(v, float) for unit in (1000, 24)):
        return True  # grams to kilograms, hours to days
    shown = {v for v in map(_value, figures(working)) if isinstance(v, float)} - {value}
    sources = {v for v in shown if v in known}
    results = [r for a in sources for b in shown for r in (a + b, a - b, b - a, a * b)]
    results.append(sum(sources))  # a total with every item listed
    return any(abs(value - r) < 0.006 for r in results)
