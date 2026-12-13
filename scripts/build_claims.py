# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Generate claims.yaml from scripts/claims_spec.yaml and scripts/bindings.yaml.

Hand-written claims (sources, definitions, assumptions, interpretations) come from the
spec; their passages are cut from the manuscript between `start` and `end`. Every value
of a computation binding becomes a computation claim whose passage is the sentence (or
table row) containing it. Review fields stay unset: coverage pending, manuscript hash
null and every source claim verified: false.

    python3 scripts/build_claims.py
"""

from __future__ import annotations

import pathlib
import re
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from numerals import ROOT, body_lines, strip_citations, tokens  # noqa: E402

SPEC = ROOT / "scripts" / "claims_spec.yaml"
BINDINGS = ROOT / "scripts" / "bindings.yaml"
OUT = ROOT / "claims.yaml"
RUN_ID = "checks"
SENTENCE_END = re.compile(r"(?<=[.;:])\s+(?=[A-Z*\\$(\[])")


def find_line(substr: str) -> str:
    hits = [line for _i, line in body_lines() if substr in line]
    if len(hits) != 1:
        raise SystemExit(f"expected one manuscript line containing {substr!r}, found {len(hits)}")
    return hits[0]


def cut(start: str, end: str) -> str:
    line = find_line(start)
    a = line.index(start)
    b = line.index(end, a) + len(end)
    return line[a:b]


def sentence_around(line: str, pos: int) -> str:
    if line.startswith("|"):
        return line.strip()
    bounds = [0] + [m.end() for m in SENTENCE_END.finditer(line)] + [len(line)]
    for a, b in zip(bounds, bounds[1:]):
        if a <= pos < b:
            return line[a:b].strip()
    return line.strip()


def reported_text(spec, words, span):
    if spec.get("sci"):
        mant, _ten, exp = words
        sign = "-" if ("{-" in span or "^-" in span) else ""
        return f"{mant.lstrip('$')} \\times 10^{{{sign}{exp}}}"
    return words[0].lstrip("$")


def main():
    spec = yaml.safe_load(SPEC.read_text())["claims"]
    bindings = yaml.safe_load(BINDINGS.read_text())["bindings"]
    claims = []
    for c in spec:
        entry = {"id": c["id"], "kind": c["kind"], "passage": cut(c["start"], c["end"])}
        if c["kind"] == "source":
            ev = dict(c["evidence"])
            ev["verified"] = False
            entry["evidence"] = ev
        else:
            entry["rationale"] = c["rationale"]
        claims.append(entry)
    seen = set()
    for b in bindings:
        if b["kind"] != "computation":
            continue
        line = find_line(b["line"])
        clean, _ = strip_citations(line)
        span = b.get("span", line)
        start = clean.index(span) if span in clean else line.index(span)
        toks = [(p, t) for p, t in tokens(clean) if start <= p < start + len(span)]
        i = 0
        for v in b["values"]:
            n = 3 if v.get("sci") else 1
            group = toks[i : i + n]
            i += n
            words = [t for _p, t in group]
            if v.get("fixed"):
                continue
            reported = reported_text(v, words, span)
            passage = sentence_around(line, group[0][0])
            base = v.get("id") or re.sub(r"[^a-z0-9]+", "-", v["pointer"].lower()).strip("-")
            cid = base
            k = 2
            while cid in seen:
                cid = f"{base}-{k}"
                k += 1
            seen.add(cid)
            ev = {
                "file": "simulation/output/results.json",
                "run_id": RUN_ID,
                "pointer": v["pointer"],
                "reported": reported,
                "units": v.get("units", b.get("units")),
                "conditions": v.get("conditions", b.get("conditions", "recorded run of run_all.py")),
            }
            if v.get("sci"):
                ev["significant_digits"] = int(v.get("decimals", 1)) + 1
            else:
                ev["decimals"] = int(v.get("decimals", 0))
                if "%" in words[0] or v.get("scale"):
                    ev["scale"] = v.get("scale", 1)
            claims.append({"id": cid, "kind": "computation", "passage": passage, "evidence": ev})
    doc = {
        "schema": 1,
        "coverage": "pending",
        "reviewed_manuscript_sha256": None,
        "claims": claims,
        "runs": [{"id": RUN_ID, "required": True, "record": "verification/checks.json"}],
    }
    OUT.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=10_000))
    print(f"wrote {len(claims)} claims ({sum(c['kind'] == 'computation' for c in claims)} computation)")


if __name__ == "__main__":
    main()
