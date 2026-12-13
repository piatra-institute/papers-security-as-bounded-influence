# Checks for "Security as Bounded Influence"

Independent recomputation of the formal results discussed in the paper. Everything is deterministic except one seeded Monte Carlo check.

- `bounded/ledger.py`: exhaustive reachable-state search of a delegating reservation ledger, with five deliberately broken rules as negative controls.
- `bounded/signal.py`: accumulation of a weak binary signal under independent, equicorrelated and AR(1) Gaussian noise, with a Monte Carlo check of the closed forms.
- `bounded/composition.py`: zero-disclosure full service under combined count reports, tested three ways (brute force, transversal number, label symmetry).
- `bounded/frontier.py`: the allocation linear programs, the closed-form comparison over 245 instances and the multi-round distance.
- `bounded/wages.py`: summaries of frozen BLS OEWS national wage estimates.

## Run

```sh
uv sync
uv run python run_all.py        # writes output/results.json and two figures
uv run pytest -q tests
```

`fetch_bls.py` downloaded the wage data once (BLS Public Data API v1); the recorded run reads only the frozen `data/bls_oews_national.json`, whose SHA-256 and fetch time are in `data/MANIFEST.json`. BLS data are in the public domain.
