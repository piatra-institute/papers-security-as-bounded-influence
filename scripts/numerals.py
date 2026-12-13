"""Shared tokenizer for the numeral audit and the claim generator.

Every numeral occurrence in the manuscript body is extracted: digit sequences (with
thousands commas, decimals, a trailing percent sign or a leading dollar sign), digits
inside inline and display math, and cardinal number words. Pandoc citation keys are
removed first (their digits are identifiers); a citation containing anything besides
keys is reported as an error by the audit. Ordinal words (first, second, ...) are outside
the scope of "numeral" here; that is a definitional choice, not a list of exempt numbers.
"""

from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper" / "PAPER.md"

NUMBER_WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
    "eighty ninety hundred thousand million billion"
).split()

CITATION = re.compile(r"\[(?:-?@[A-Za-z0-9_:.\-]+)(?:\s*;\s*-?@[A-Za-z0-9_:.\-]+)*\]")
ANY_BRACKET_CITE = re.compile(r"\[[^\]]*@[A-Za-z][^\]]*\]")
DIGITS = re.compile(r"\$?\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|\$?\d+(?:\.\d+)?%?")
WORDS = re.compile(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", re.IGNORECASE)


def body_lines(text: str | None = None):
    """Yield (line_number, line) for manuscript lines that carry prose, tables or captions."""
    text = PAPER.read_text() if text is None else text
    lines = text.splitlines()
    in_front = False
    for i, line in enumerate(lines, start=1):
        if i == 1 and line.strip() == "---":
            in_front = True
            continue
        if in_front:
            if line.strip() == "---":
                in_front = False
            continue
        if line.startswith("## References"):
            break
        if line.strip():
            yield i, line


ATTRIBUTES = re.compile(r"\)\{width=[^}]*\}")


def strip_citations(line: str) -> tuple[str, list[str]]:
    """Remove pure-key citations and Pandoc image attributes ({width=...}, layout markup);
    return the cleaned line (same length) and any citation with extra text."""
    cleaned = CITATION.sub(lambda m: " " * len(m.group(0)), line)
    cleaned = ATTRIBUTES.sub(lambda m: ")" + " " * (len(m.group(0)) - 1), cleaned)
    leftovers = [m.group(0) for m in ANY_BRACKET_CITE.finditer(cleaned)]
    return cleaned, leftovers


def tokens(line: str):
    """Return [(start, token)] for every numeral occurrence in an already-cleaned line."""
    found = []
    for m in DIGITS.finditer(line):
        found.append((m.start(), m.group(0)))
    for m in WORDS.finditer(line):
        found.append((m.start(), m.group(0)))
    found.sort()
    return found
