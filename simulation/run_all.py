"""Recompute every number reported in the paper and write output/results.json.

    uv run python run_all.py
"""

from __future__ import annotations

import json
import pathlib
import platform
import sys
import time

import matplotlib
import numpy
import scipy

from bounded import composition, figures, frontier, ledger, signal, wages

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "output"
SEED = 20261213


def ledger_section():
    budgets = [(1,), (2,), (3,), (4,), (5,), (6,), (1, 1), (2, 1), (2, 2), (3, 2)]
    exhaustive = {}
    for B in budgets:
        r = ledger.explore(B)
        exhaustive[",".join(map(str, B))] = {
            "states": r["states"],
            "transitions": r["transitions"],
            "max_shortest_depth": r["max_depth"],
            "violation": r["violation"],
        }
    histories = {}
    for B in [(3,), (2, 1)]:
        histories[",".join(map(str, B))] = {str(L): ledger.count_histories(B, L) for L in range(1, 13)}
    controls = {}
    for name, desc in ledger.BROKEN_RULES.items():
        r = ledger.explore((4,), broken=name, max_depth=12)
        controls[name] = {"description": desc, "violation": r["violation"]}
    return {
        "exhaustive": exhaustive,
        "total_states": sum(v["states"] for v in exhaustive.values()),
        "total_transitions": sum(v["transitions"] for v in exhaustive.values()),
        "violations_under_correct_rules": sum(v["violation"] is not None for v in exhaustive.values()),
        "histories_up_to_length": histories,
        "histories_total_len12_B3": sum(histories["3"].values()),
        "negative_controls": controls,
        "controls_caught": sum(v["violation"] is not None for v in controls.values()),
        "fresh_allowance_example": ledger.fresh_allowance_growth(100, 10, 2),
    }


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    results = {
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": numpy.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
            "seed": SEED,
        }
    }
    results["ledger"] = ledger_section()
    sig = signal.run(seed=SEED)
    comp = composition.run()
    grid = frontier.run_theorem_grid()
    views = frontier.run_views()
    session = frontier.run_session()
    results["signal"] = {k: v for k, v in sig.items() if not k.startswith("_")}
    results["composition"] = comp
    results["frontier"] = {
        "instances": grid["instances"],
        "max_abs_error": grid["max_abs_error"],
        "max_tv_excess": grid["max_tv_excess"],
        "views_m6_k2_d2": views,
        "session": session,
    }
    results["wages"] = wages.run()

    figures.signal_figure(sig, OUT / "fig_signal.pdf")
    figures.composition_figure(comp, views, OUT / "fig_composition.pdf")

    checks = {
        "ledger_no_violation": results["ledger"]["violations_under_correct_rules"] == 0,
        "ledger_all_controls_caught": results["ledger"]["controls_caught"] == len(ledger.BROKEN_RULES),
        "composition_counts_match_seed": [comp["six_workers"]["counts"][str(j)]["full"] for j in range(1, 6)] == [10, 45, 60, 15, 0],
        "composition_criteria_agree": comp["six_workers"]["criterion_disagreements"] == 0 and comp["eight_workers"]["criterion_disagreements"] == 0,
        "eight_worker_triples_match_seed": comp["eight_workers"]["counts"]["3"]["full"] == 3360,
        "theorem_grid_within_1e-7": grid["max_abs_error"] < 1e-7,
        "signal_monte_carlo_within_4_se": sig["monte_carlo"]["max_abs_z"] < 4,
    }
    results["checks"] = checks
    results["all_checks_pass"] = all(checks.values())
    results["runtime_seconds"] = round(time.time() - t0, 1)
    (OUT / "results.json").write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    print(json.dumps(checks, indent=1))
    if not results["all_checks_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
