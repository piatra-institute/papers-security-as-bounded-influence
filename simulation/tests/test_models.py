"""Fast tests of the models behind run_all.py."""

import math
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from bounded import composition, frontier, ledger, signal  # noqa: E402


def test_ledger_correct_rules_hold():
    for B in [(1,), (2,), (3,), (1, 1)]:
        assert ledger.explore(B)["violation"] is None


def test_ledger_controls_are_caught():
    for name in ledger.BROKEN_RULES:
        v = ledger.explore((3,), broken=name, max_depth=10)["violation"]
        assert v is not None, name


def test_refund_breaks_coverage_not_sum():
    v = ledger.explore((2,), broken="refund_uncertain", max_depth=10)["violation"]
    assert v["issue"] == "coverage"


def test_fresh_allowance_arithmetic():
    g = ledger.fresh_allowance_growth(100, 10, 2)
    assert g["processes"] == 111 and g["total_allowance_minted"] == 11100


def test_composition_counts_six():
    counts, dis = composition.family_counts(6)
    assert dis == 0
    assert [counts[str(j)]["full"] for j in range(1, 6)] == [10, 45, 60, 15, 0]


def test_worked_example():
    w = composition.worked_example()
    assert w["side_codes"] == ["000", "011", "101", "110", "001", "110"]
    assert w["prefixes"]["2"]["universal_receipts"] and not w["prefixes"]["3"]["universal_receipts"]


def test_signal_closed_forms():
    assert abs(signal.accuracy(0.01, 1) - 0.50399) < 1e-5
    assert abs(signal.accuracy(0.01, 10_000) - 0.841345) < 1e-6
    assert signal.samples_needed_independent(0.01, 0.9) == 16424
    assert signal.samples_needed_equicorrelated(0.01, 0.9, 1e-4) is None
    assert signal.info_ar1(1, 0.5) == 1.0
    assert math.isclose(signal.info_ar1(50, 0.0), 50.0)


def test_frontier_matches_theorem_small():
    for m, k, d in [(4, 1, 2), (4, 2, 2), (5, 2, 1)]:
        for delta in (0.0, 0.1, 0.5):
            lp = frontier.solve(m, k, d, delta)["success"]
            assert abs(lp - frontier.theorem_value(m, k, d, delta)) < 1e-7
