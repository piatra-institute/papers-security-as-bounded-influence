"""Zero-disclosure full service under composed count reports.

Model (seed manuscript, Proposition 4): 2n machines, k = n-1 privately occupied (any
k-set is possible), one public job needs d = 2 free machines. A balanced split divides
the machines into two halves of n; its report is the number of assigned machines in a
fixed half. A family of splits is reported jointly, so the receipt of an assignment S
is the vector of its counts.

Zero distance with success probability one requires a receipt that is feasible in every
occupancy state (any receipt with positive probability in one state must have positive
probability in every state). Three independent tests of that condition are computed:

  brute force     a receipt value r such that every occupancy leaves some S with receipt r;
  transversal     some receipt class E_r (a graph on the machines) has vertex-cover
                  number >= k + 1, found by exhaustive search over vertex sets;
  label symmetry  label each machine by its vector of sides; a perfect matching whose pairs
                  cross every split exists iff every label occurs as often as its complement.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from math import comb


def balanced_splits(m: int):
    """Canonical halves: m/2-subsets containing machine 0 (one per unordered split)."""
    n = m // 2
    return [frozenset(c) for c in combinations(range(m), n) if 0 in c]


def receipt(S, family):
    return tuple(len(S & half) for half in family)


def universal_receipts(m: int, k: int, d: int, family):
    """Receipt values feasible in every occupancy state (brute force)."""
    machines = range(m)
    assignments = [frozenset(S) for S in combinations(machines, d)]
    classes: dict = {}
    for S in assignments:
        classes.setdefault(receipt(S, family), []).append(S)
    universal = []
    for r, members in classes.items():
        if all(any(not (S & H) for S in members) for H in map(frozenset, combinations(machines, k))):
            universal.append(r)
    return universal, classes


def has_small_cover(edges, m: int, k: int) -> bool:
    """True if some set of at most k machines meets every edge (exhaustive search)."""
    for size in range(0, k + 1):
        for C in combinations(range(m), size):
            Cs = set(C)
            if all(e & Cs for e in edges):
                return True
    return False


def feasible_transversal(m: int, k: int, family) -> bool:
    """Some receipt class has vertex-cover number at least k + 1."""
    _u, classes = universal_receipts(m, k, 2, family)
    return any(not has_small_cover(members, m, k) for members in classes.values())


def labels(m: int, family):
    return [tuple(int(i in half) for half in family) for i in range(m)]


def feasible_label_symmetry(m: int, family) -> bool:
    cnt = Counter(labels(m, family))
    return all(cnt[v] == cnt[tuple(1 - x for x in v)] for v in cnt)


def perfect_matchings(items):
    items = list(items)
    if not items:
        yield []
        return
    a = items[0]
    for i in range(1, len(items)):
        b = items[i]
        rest = items[1:i] + items[i + 1 :]
        for pm in perfect_matchings(rest):
            yield [(a, b)] + pm


def compatible_splits(matching, splits):
    """Splits in which every pair of the matching lies on opposite sides."""
    return frozenset(h for h in splits if all((a in h) != (b in h) for a, b in matching))


def family_counts(m: int, max_size: int | None = None, brute_force: bool = True):
    """Count families of each size that admit zero-disclosure full service.

    Uses the label-symmetry criterion for counting and, when brute_force is set,
    the brute-force and transversal tests on every family as independent checks.
    """
    n = m // 2
    k = n - 1
    splits = balanced_splits(m)
    max_size = len(splits) if max_size is None else max_size
    out = {}
    disagreements = 0
    for j in range(1, max_size + 1):
        full = 0
        total = 0
        for fam in combinations(splits, j):
            total += 1
            sym = feasible_label_symmetry(m, fam)
            if brute_force:
                bf = bool(universal_receipts(m, k, 2, fam)[0])
                tv = feasible_transversal(m, k, fam)
                if not (sym == bf == tv):
                    disagreements += 1
            full += sym
        out[str(j)] = {"full": full, "total": total}
    return out, disagreements


def matching_structure(m: int):
    """Perfect matchings, splits compatible with each, and pairwise overlaps."""
    splits = balanced_splits(m)
    pms = list(perfect_matchings(range(m)))
    compat = [compatible_splits(pm, splits) for pm in pms]
    sizes = Counter(len(c) for c in compat)
    overlaps = Counter(len(a & b) for a, b in combinations(compat, 2))
    # Families of size j that sit inside some compatible set (feasible by the matching criterion).
    feasible_by_size = {}
    for j in range(1, max(len(c) for c in compat) + 2):
        fams = set()
        for c in compat:
            for f in combinations(sorted(c, key=sorted), j):
                fams.add(frozenset(f))
        feasible_by_size[str(j)] = len(fams)
    return {
        "splits": len(splits),
        "perfect_matchings": len(pms),
        "compatible_split_counts": {str(a): b for a, b in sorted(sizes.items())},
        "pairwise_overlap_counts": {str(a): b for a, b in sorted(overlaps.items())},
        "feasible_by_size_from_matchings": feasible_by_size,
    }


def minimal_infeasible(m: int, max_size: int):
    """Minimal infeasible families (every proper subfamily feasible), by size."""
    splits = balanced_splits(m)
    feas = {}
    out = {}
    for j in range(1, max_size + 1):
        count = 0
        for fam in combinations(splits, j):
            ok = feasible_label_symmetry(m, fam)
            feas[frozenset(fam)] = ok
            if not ok and (j == 1 or all(feas[frozenset(sub)] for sub in combinations(fam, j - 1))):
                count += 1
        out[str(j)] = count
    return out


def worked_example():
    """The seed's three reports on six workers (halves {1,2,5}, {1,3,5}, {1,4,6}, workers 1-indexed)."""
    fam = [frozenset({0, 1, 4}), frozenset({0, 2, 4}), frozenset({0, 3, 5})]
    out = {}
    for j in (1, 2, 3):
        sub = fam[:j]
        u, _ = universal_receipts(6, 2, 2, sub)
        out[str(j)] = {"universal_receipts": [list(r) for r in u], "label_symmetric": feasible_label_symmetry(6, sub)}
    codes = ["".join("0" if i in h else "1" for h in fam) for i in range(6)]
    return {"prefixes": out, "side_codes": codes}


def run():
    six, dis6 = family_counts(6)
    eight, dis8 = family_counts(8, max_size=3, brute_force=True)
    eight4, _ = family_counts(8, max_size=4, brute_force=False)
    return {
        "six_workers": {"counts": six, "criterion_disagreements": dis6},
        "six_structure": matching_structure(6),
        "six_minimal_infeasible": minimal_infeasible(6, 10),
        "eight_workers": {"counts": eight, "criterion_disagreements": dis8, "count_four": eight4["4"]},
        "eight_structure": matching_structure(8),
        "worked_example": worked_example(),
        "binomials": {"C10_3": comb(10, 3), "C10_4": comb(10, 4), "C10_5": comb(10, 5)},
    }
