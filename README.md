# Security as Bounded Influence

A historical test and a formal model. The first half checks the claim that secure computing was solved by the mid-1980s and abandoned for reasons of incentive and pay, against primary sources and 2025 BLS wage data. The second half defines security as the capacity to bound the consequences other systems can extract from interaction, including unintended ones, and checks three consequences exactly: a budget ledger that survives delegation, the accumulation of a weak incidental signal under correlated noise, and the composition of perfectly private count reports.

[Read the paper](https://piatra.institute/papers/security-as-bounded-influence.pdf) · [Manuscript](paper/PAPER.md) · [Computations and data](simulation/README.md)

## Build

```bash
uv run build.py          # -> paper/PAPER.pdf  (vendored canonical recipe)
```

Requires `pandoc` and `xelatex` on PATH. From the workspace you can also run `papers build security-as-bounded-influence`.

## Reproduce

```bash
cd simulation
uv run python run_all.py     # -> output/results.json and the two figures
uv run pytest -q tests
```

The wage data are frozen in `simulation/data/` with SHA-256 hashes in `MANIFEST.json`; `fetch_bls.py` records how they were retrieved and is not needed to reproduce the results. `scripts/build_claims.py` regenerates `claims.yaml`, and `scripts/numeral_audit.py` checks that every numeral in the manuscript is bound to a computation, a source claim, a reference year or a stated model constant.
