"""Worst-case service under a pairwise total-variation limit, as a linear program.

m distinguishable machines; an unknown set H of k machines is privately occupied (every
k-set possible); a public job needs d free machines. In state H the scheduler outputs a
receipt y = view(S) for a d-set S disjoint from H, or refusal. Variables p[H, y] form a
distribution over the receipts feasible in H. Maximize t subject to t <= 1 - p[H, refuse]
for all H and TV(p[H], p[J]) <= delta for all pairs, written with common-mass variables
z[H, J, y] <= p[H, y], z <= p[J, y], sum_y z >= 1 - delta (TV = 1 - sum_y min).
No symmetry or uniform selection is imposed.
"""

from __future__ import annotations

from itertools import combinations
from math import comb

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

REFUSE = ("refuse",)


def view_exact(S, m):
    return tuple(sorted(S))


def make_group_view(groups):
    def view(S, m):
        return tuple(sum(1 for x in S if x in g) for g in groups)

    return view


def view_success(S, m):
    return ("success",)


def solve(m: int, k: int, d: int, delta: float, view=view_exact):
    states = [frozenset(H) for H in combinations(range(m), k)]
    feasible = []
    for H in states:
        ys = {view(S, m) for S in combinations(range(m), d) if not (set(S) & H)}
        feasible.append(sorted(ys, key=repr) + [REFUSE])
    # variable indexing
    idx = {}
    nvar = 0
    for h, ys in enumerate(feasible):
        for y in ys:
            idx[("p", h, y)] = nvar
            nvar += 1
    t_index = nvar
    nvar += 1
    pairs = list(combinations(range(len(states)), 2))
    common = []
    for h, j in pairs:
        shared = set(feasible[h]) & set(feasible[j])
        common.append(sorted(shared, key=repr))
        for y in common[-1]:
            idx[("z", h, j, y)] = nvar
            nvar += 1

    rows, cols, vals, b_ub = [], [], [], []
    r = 0

    def add(entries, rhs):
        nonlocal r
        for c, v in entries:
            rows.append(r)
            cols.append(c)
            vals.append(v)
        b_ub.append(rhs)
        r += 1

    for h in range(len(states)):  # t - (1 - p_refuse) <= 0  ->  t + p_refuse <= 1
        add([(t_index, 1.0), (idx[("p", h, REFUSE)], 1.0)], 1.0)
    for (h, j), ys in zip(pairs, common):
        for y in ys:
            z = idx[("z", h, j, y)]
            add([(z, 1.0), (idx[("p", h, y)], -1.0)], 0.0)
            add([(z, 1.0), (idx[("p", j, y)], -1.0)], 0.0)
        add([(idx[("z", h, j, y)], -1.0) for y in ys], -(1.0 - delta))
    A_ub = coo_matrix((vals, (rows, cols)), shape=(r, nvar)).tocsr()

    eq_rows, eq_cols, eq_vals = [], [], []
    for h, ys in enumerate(feasible):
        for y in ys:
            eq_rows.append(h)
            eq_cols.append(idx[("p", h, y)])
            eq_vals.append(1.0)
    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(len(states), nvar)).tocsr()
    b_eq = np.ones(len(states))
    c = np.zeros(nvar)
    c[t_index] = -1.0
    res = linprog(c, A_ub=A_ub, b_ub=np.array(b_ub), A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    x = res.x
    # Recompute the realised worst pairwise TV from the solution itself.
    dists = []
    for h, j in pairs:
        ph = {y: x[idx[("p", h, y)]] for y in feasible[h]}
        pj = {y: x[idx[("p", j, y)]] for y in feasible[j]}
        keys = set(ph) | set(pj)
        dists.append(0.5 * sum(abs(ph.get(y, 0.0) - pj.get(y, 0.0)) for y in keys))
    return {"success": float(x[t_index]), "worst_tv": float(max(dists) if dists else 0.0), "vars": nvar, "constraints": r + len(states)}


def theorem_value(m: int, k: int, d: int, delta: float) -> float:
    cval = 1.0 - comb(max(0, m - 2 * k), d) / comb(m - k, d)
    return min(1.0, delta / cval)


DELTAS = [0.0, 0.05, 0.10, 0.25, 0.50, 0.75, 1.0]


def run_theorem_grid():
    rows = []
    for m in range(2, 7):
        for k in range(1, m):
            for d in range(1, m - k + 1):
                for delta in DELTAS:
                    sol = solve(m, k, d, delta)
                    exact = theorem_value(m, k, d, delta)
                    rows.append({"m": m, "k": k, "d": d, "delta": delta, "lp": sol["success"], "theorem": exact,
                                 "error": abs(sol["success"] - exact), "worst_tv": sol["worst_tv"]})
    max_err = max(r["error"] for r in rows)
    max_tv_excess = max(r["worst_tv"] - r["delta"] for r in rows)
    return {"instances": len(rows), "max_abs_error": max_err, "max_tv_excess": max_tv_excess, "rows": rows}


def run_views():
    m, k, d = 6, 2, 2
    views = {
        "exact": view_exact,
        "three_pairs": make_group_view([{0, 1}, {2, 3}, {4, 5}]),
        "two_triples": make_group_view([{0, 1, 2}, {3, 4, 5}]),
        "success_only": view_success,
    }
    # The seed's composed reports (halves {1,2,5}, {1,3,5}, {1,4,6}, 1-indexed).
    fam = [{0, 1, 4}, {0, 2, 4}, {0, 3, 5}]
    for j in (1, 2, 3):
        views[f"composed_{j}"] = make_group_view(fam[:j])
    deltas = [0.0, 0.05, 0.10, 0.25, 0.50, 0.75, 1.0]
    out = {name: {f"{dl:g}": solve(m, k, d, dl, v)["success"] for dl in deltas} for name, v in views.items()}
    return out


def session_tv(p: float, c: float, rounds: int) -> float:
    """TV between the least-overlapping states after independent rounds (closed form)."""
    return 1.0 - (1.0 - p * c) ** rounds


def session_tv_enumerated(m: int, k: int, d: int, p: float, rounds: int) -> float:
    """Brute-force TV of the product distributions for two least-overlapping states
    under the uniform mechanism (admit with probability p, uniform free d-set)."""
    from itertools import product

    H = frozenset(range(k))
    # choose J to minimise the overlap of free sets: occupy machines outside H first
    others = [x for x in range(m) if x not in H]
    J = frozenset((others + list(H))[:k])

    def dist(occ):
        free = [x for x in range(m) if x not in occ]
        sets = list(combinations(free, d))
        out = {REFUSE: 1.0 - p}
        for S in sets:
            out[tuple(S)] = p / len(sets)
        return out

    a, b = dist(H), dist(J)
    keys = sorted(set(a) | set(b), key=repr)
    total = 0.0
    for seq in product(keys, repeat=rounds):
        pa = np.prod([a.get(y, 0.0) for y in seq])
        pb = np.prod([b.get(y, 0.0) for y in seq])
        total += abs(pa - pb)
    return 0.5 * total


def run_session():
    m, k, d = 6, 2, 2
    cval = 1.0 - comb(max(0, m - 2 * k), d) / comb(m - k, d)
    p_one = 0.1 / cval  # admission probability giving single-round TV 0.1
    closed = {str(r): session_tv(p_one, cval, r) for r in range(1, 11)}
    enumerated = {str(r): session_tv_enumerated(m, k, d, p_one, r) for r in range(1, 5)}
    max_gap = max(abs(closed[r] - enumerated[r]) for r in enumerated)
    # admission probability keeping a ten-round session at TV 0.1
    p_session = (1.0 - 0.9 ** (1 / 10)) / cval
    return {"c": cval, "p_single_round": p_one, "tv_by_rounds": closed, "tv_enumerated": enumerated,
            "max_gap_closed_vs_enumerated": max_gap, "p_for_session_tv_0.1_over_10_rounds": p_session}
