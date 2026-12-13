# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Exhaustive numeral audit for paper/PAPER.md.

Every numeral occurrence in the manuscript body (digits, digits in math, cardinal number
words; see numerals.py) must be bound by exactly one entry of scripts/bindings.yaml.
There is no allowlist: a binding names the manuscript line, the span that contains the
occurrence and what the number is.

Binding kinds and their checks:
  computation  each token in the span is checked, in order, against a JSON pointer in
               simulation/output/results.json with scale and decimals (sci: true consumes
               mantissa, 10 and exponent tokens); a value marked fixed: true is a model
               input or formula constant inside the same span and carries a note;
  reference    the token equals the issued year of the cited reference (references.yaml);
  provenance   the token occurs as a number in a string field of results.json (retrieval date);
  source       the span lies in the passage of the named kind-source claim in claims.yaml;
  model, enumeration, name, structure, hypothesis
               definitional numbers (model parameters and formula constants, counts of
               items listed in the text, names such as seL4, labels such as Proposition 1,
               the dating used by the hypothesis under test); each needs a note.

Exit status 0 only when every occurrence is bound once, every binding matches at least
one occurrence and every check passes.

    python3 scripts/numeral_audit.py
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from numerals import ROOT, body_lines, strip_citations, tokens  # noqa: E402

RESULTS = ROOT / "simulation" / "output" / "results.json"
BINDINGS = ROOT / "scripts" / "bindings.yaml"
REFS = ROOT / "references.yaml"
CLAIMS = ROOT / "claims.yaml"
DEFINITIONAL = {"model", "enumeration", "name", "structure", "hypothesis"}


def pointer(data, path):
    for part in path.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        data = data[int(part)] if isinstance(data, list) else data[part]
    return data


def as_decimal(token: str) -> Decimal:
    return Decimal(token.strip("$").replace(",", "").removesuffix("%"))


def rounded(value, scale, decimals) -> Decimal:
    v = Decimal(repr(float(value))) * Decimal(str(scale))
    return v.quantize(Decimal(1).scaleb(-int(decimals)), rounding=ROUND_HALF_UP)


def check_value(spec, toks, results, span_text):
    """Consume tokens for one value spec; return (number consumed, error or None)."""
    if spec.get("fixed"):
        if not spec.get("note"):
            return 1, "a fixed (definitional) value needs a note"
        return 1, None
    value = pointer(results, spec["pointer"])
    if spec.get("sci"):
        if len(toks) < 3:
            return len(toks), "scientific value needs mantissa, 10 and exponent tokens"
        mant, ten, exp = toks[:3]
        v = float(value)
        text = f"{v:.{int(spec.get('decimals', 1))}e}"
        m, e = text.split("e")
        if ten != "10" or Decimal(m) != as_decimal(mant) or abs(int(e)) != int(exp):
            return 3, f"{spec['pointer']}={v!r} formats as {text}, manuscript has {mant} x 10^{exp}"
        if (int(e) < 0) != ("{-" in span_text or "^-" in span_text):
            return 3, "exponent sign differs"
        return 3, None
    tok = toks[0]
    if "%" in tok and spec.get("scale") != 100:
        return 1, "percentage needs scale 100"
    got = rounded(value, spec.get("scale", 1), spec.get("decimals", 0))
    try:
        shown = as_decimal(tok)
    except Exception:
        return 1, f"token {tok!r} is not a numeral for {spec['pointer']} (misaligned values?)"
    if got != shown:
        return 1, f"{spec['pointer']}={value!r} rounds to {got}, manuscript has {tok}"
    return 1, None


def main() -> int:
    results = json.loads(RESULTS.read_text())
    bindings = yaml.safe_load(BINDINGS.read_text())["bindings"]
    refs = {r["id"]: r for r in yaml.safe_load(REFS.read_text())["references"]}
    claims = {c["id"]: c for c in (yaml.safe_load(CLAIMS.read_text()).get("claims") or [])} if CLAIMS.exists() else {}
    lines = list(body_lines())
    errors = []
    used = [0] * len(bindings)
    total = 0
    bound = 0
    for lineno, raw in lines:
        clean, leftovers = strip_citations(raw)
        for cite in leftovers:
            errors.append(f"line {lineno}: citation with locator or text inside brackets: {cite}")
        toks = tokens(clean)
        total += len(toks)
        owner = [None] * len(toks)
        for bi, b in enumerate(bindings):
            if b["line"] not in raw:
                continue
            span = b.get("span", raw)
            start = 0
            hits = []
            while True:
                j = clean.find(span, start) if span in clean else raw.find(span, start)
                if j < 0:
                    break
                hits.append((j, j + len(span)))
                start = j + 1
            if not hits:
                continue
            used[bi] += 1
            mine = [k for k, (pos, _t) in enumerate(toks) if any(a <= pos < z for a, z in hits)]
            for k in mine:
                if owner[k] is not None:
                    errors.append(f"line {lineno}: token {toks[k][1]!r} bound twice (bindings {owner[k]} and {bi})")
                owner[k] = bi
            kind = b["kind"]
            words = [toks[k][1] for k in mine]
            if kind == "computation":
                specs = b["values"]
                i = 0
                for spec in specs:
                    if i >= len(words):
                        errors.append(f"line {lineno}: binding {bi} has more values than tokens")
                        break
                    n, err = check_value(spec, words[i:], results, span)
                    if err:
                        errors.append(f"line {lineno}: {err}")
                    i += n
                if i != len(words):
                    errors.append(f"line {lineno}: binding {bi} covers {len(words)} tokens but checks {i}")
            elif kind == "reference":
                ref = refs.get(b["cite"])
                year = str(ref["issued"]["date-parts"][0][0]) if ref else None
                for w in words:
                    if w != year:
                        errors.append(f"line {lineno}: {w} is not the issued year of {b['cite']} ({year})")
            elif kind == "source":
                c = claims.get(b["claim"])
                if not c or c.get("kind") != "source" or span not in c.get("passage", ""):
                    errors.append(f"line {lineno}: source claim {b['claim']} missing or does not contain {span!r}")
            elif kind == "provenance":
                text = str(pointer(results, b["pointer"]))
                digits = re.findall(r"\d+", text)
                for w in words:
                    if str(int(w)) not in [str(int(d)) for d in digits]:
                        errors.append(f"line {lineno}: {w} does not occur in {b['pointer']} ({text})")
            elif kind in DEFINITIONAL:
                if not b.get("note"):
                    errors.append(f"line {lineno}: binding {bi} ({kind}) needs a note")
            else:
                errors.append(f"line {lineno}: unknown kind {kind}")
        for k, (pos, tok) in enumerate(toks):
            if owner[k] is None:
                errors.append(f"line {lineno}: UNBOUND {tok!r} at column {pos}: ...{clean[max(0, pos - 30):pos + 20]}...")
            else:
                bound += 1
    for bi, n in enumerate(used):
        if n == 0:
            errors.append(f"binding {bi} matches no occurrence: line={bindings[bi]['line']!r} span={bindings[bi].get('span')!r}")
    unbound = sum(1 for e in errors if "UNBOUND" in e)
    print(f"numeral occurrences: {total}; bound: {bound}; unbound: {unbound}; bindings: {len(bindings)}; errors: {len(errors)}")
    for e in errors:
        print("  " + e)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
