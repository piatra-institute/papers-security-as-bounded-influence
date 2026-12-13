# Audit

Dated log of editorial passes and verification runs. Newest first.

## 2026-12-13 · First edition built

Scope: write the paper from the owner's commission and the seed conversation of 13 December 2026; research and freeze the bibliography; rebuild the seed's formal results in an independent uv project; freeze the BLS wage data; bind every claim and numeral. No independent editorial or visual review was run, by instruction; the protected review records are untouched.

Changes:

- Manuscript `paper/PAPER.md` (about 8,200 words in the body, abstract 248 words), two figures, five tables.
- `simulation/`: ledger search, accumulation model, allocation linear programs, composition counts, wage summary; frozen OEWS data with SHA-256 in `data/MANIFEST.json`; 8 unit tests.
- `references.yaml` (41 CSL entries), `sources.md` (inspected material and depth per source), `research.md`, `brief.md`, `editorial.md`, `README.md`, `metadata.yaml` (status built), `CITATION.cff`.
- `scripts/build_claims.py` generates `claims.yaml` (152 claims: 127 computation, 16 source, 9 definition, assumption or interpretation) from `scripts/claims_spec.yaml` and `scripts/bindings.yaml`; `scripts/numeral_audit.py` checks every numeral occurrence, number words included, with no allowlist.

Verification:

- recorded run: `papers run security-as-bounded-influence --id checks --cwd simulation ... -- uv run python run_all.py`: PASS, record `verification/checks.json`; every internal check true.
- tests: `uv run pytest -q tests` in `simulation/`: 8 passed.
- numeral audit: 333 occurrences, 333 bound, 0 unbound, 0 errors.
- claims: `papers claims`: 137 PASS, 17 NEEDS_REVIEW (16 source claims unverified by design, coverage pending), no mismatch.
- refs: `papers refs --verify`: no FAIL; 5 NEEDS_REVIEW (registry records lack a year), 8 without DOI.
- standards: `papers standards`: no FAIL; abstract 248 words; no collection self-reference.
- build: `papers build`: 22 pages, no missing-character warnings; every page rendered with `pdftoppm -r 80` and inspected; table headers and a figure legend fixed after inspection.
- typography: no em dash and no arrow glyph in any written file; no absolute paths or usernames in tracked files.
- check: `papers check` => NEEDS_REVIEW with no FAIL (source claims unverified, no editorial or visual review record).
