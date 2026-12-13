"""Exhaustive check of a delegating reservation ledger.

State (vector budget B with q components, nonnegative integers):
  F            free funds
  holds        multiset of (amount, consumed, status), status 'open' or 'uncertain'
  zombies      multiset of (amount, consumed) for retired holds whose executor may still run
  U, X         settled consumption and retired amounts
  A            total physical consumption so far (the quantity the ledger must cover)

Invariants checked in every reachable state:
  conservation  F + H + Q + U + X == B and every component >= 0,
                where H and Q sum open and uncertain hold amounts;
  coverage      A + F <= B (actual work never exceeds what has left the free pool);
  cap           every executor's consumption <= its hold amount.

Correct rules follow the transition table of the seed manuscript (admit, delegate, settle,
lose contact, resolve with proof of stop, retire). An executor may consume one unit at a
time while its consumption is below its hold amount, whether the ledger considers it open,
uncertain or retired: a lost or retired worker is not assumed to have stopped.
Broken variants are negative controls that the search must catch.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import product

OPEN, UNCERTAIN = "open", "uncertain"

BROKEN_RULES = {
    "refund_uncertain": "return an uncertain hold's unused part to the free pool without proof of stop",
    "mint_on_delegate": "give a child a fresh allowance without debiting the parent hold",
    "settle_keeps_hold": "settle without removing the hold (replayed settlement)",
    "settle_full_refund": "on settlement return the whole hold to the free pool and also record consumption",
    "uncapped_executor": "let an executor consume beyond its hold amount",
}


def vadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def vsub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def vle(a, b):
    return all(x <= y for x, y in zip(a, b))


def vzero(q):
    return (0,) * q


def nonzero_vectors_upto(v):
    """All nonzero integer vectors r with 0 <= r <= v componentwise."""
    for r in product(*(range(x + 1) for x in v)):
        if any(r):
            yield r


@dataclass(frozen=True)
class State:
    F: tuple
    holds: tuple  # sorted tuple of (amount, consumed, status)
    zombies: tuple  # sorted tuple of (amount, consumed)
    U: tuple
    X: tuple
    A: tuple

    @staticmethod
    def initial(B):
        q = len(B)
        z = vzero(q)
        return State(tuple(B), (), (), z, z, z)

    def with_(self, **kw):
        d = dict(F=self.F, holds=self.holds, zombies=self.zombies, U=self.U, X=self.X, A=self.A)
        d.update(kw)
        d["holds"] = tuple(sorted(d["holds"]))
        d["zombies"] = tuple(sorted(d["zombies"]))
        return State(**d)


def totals(s: State):
    q = len(s.F)
    H = vzero(q)
    Q = vzero(q)
    for amount, _c, status in s.holds:
        if status == OPEN:
            H = vadd(H, amount)
        else:
            Q = vadd(Q, amount)
    return H, Q


def check(s: State, B) -> str | None:
    H, Q = totals(s)
    total = vadd(vadd(vadd(vadd(s.F, H), Q), s.U), s.X)
    if total != tuple(B) or any(x < 0 for v in (s.F, H, Q, s.U, s.X) for x in v):
        return "conservation"
    if not vle(vadd(s.A, s.F), B):
        return "coverage"
    for amount, consumed, _st in s.holds:
        if not vle(consumed, amount):
            return "cap"
    for amount, consumed in s.zombies:
        if not vle(consumed, amount):
            return "cap"
    return None


def successors(s: State, broken: str | None = None):
    """Yield (label, next_state) for every enabled transition."""
    q = len(s.F)
    units = [tuple(1 if j == i else 0 for j in range(q)) for i in range(q)]
    holds = list(s.holds)

    # admit r <= F
    for r in nonzero_vectors_upto(s.F):
        yield f"admit {r}", s.with_(F=vsub(s.F, r), holds=holds + [(r, vzero(q), OPEN)])

    for i, (amount, consumed, status) in enumerate(holds):
        rest = holds[:i] + holds[i + 1 :]
        # an executor consumes one unit
        for e in units:
            nc = vadd(consumed, e)
            if broken == "uncapped_executor" or vle(nc, amount):
                yield f"consume h{i}", s.with_(holds=rest + [(amount, nc, status)], A=vadd(s.A, e))
        if status == OPEN:
            # delegate: split the unconsumed part of the hold into a child hold
            for r1 in nonzero_vectors_upto(vsub(amount, consumed)):
                if not any(vsub(amount, r1)):
                    continue  # the parent keeps a nonzero remainder; zero-amount holds never arise
                child = (r1, vzero(q), OPEN)
                if broken == "mint_on_delegate":
                    yield f"delegate h{i} {r1}", s.with_(holds=rest + [(amount, consumed, status), child])
                else:
                    yield f"delegate h{i} {r1}", s.with_(holds=rest + [(vsub(amount, r1), consumed, status), child])
            # settle after proof of stop: the executor is gone
            if broken == "settle_keeps_hold":
                yield f"settle h{i}", s.with_(U=vadd(s.U, consumed), F=vadd(s.F, vsub(amount, consumed)), holds=holds)
            elif broken == "settle_full_refund":
                yield f"settle h{i}", s.with_(U=vadd(s.U, consumed), F=vadd(s.F, amount), holds=rest)
            else:
                yield f"settle h{i}", s.with_(U=vadd(s.U, consumed), F=vadd(s.F, vsub(amount, consumed)), holds=rest)
            # lose contact
            yield f"lose h{i}", s.with_(holds=rest + [(amount, consumed, UNCERTAIN)])
        else:
            # resolve with proof of stop and final usage
            yield f"resolve h{i}", s.with_(U=vadd(s.U, consumed), F=vadd(s.F, vsub(amount, consumed)), holds=rest)
            # retire without proof: the executor may continue up to its amount
            yield f"retire h{i}", s.with_(X=vadd(s.X, amount), holds=rest, zombies=list(s.zombies) + [(amount, consumed)])
            if broken == "refund_uncertain":
                # executor keeps running, but its unused part is treated as free again
                yield f"refund h{i}", s.with_(
                    U=vadd(s.U, consumed),
                    F=vadd(s.F, vsub(amount, consumed)),
                    holds=rest,
                    zombies=list(s.zombies) + [(amount, consumed)],
                )

    zombies = list(s.zombies)
    for i, (amount, consumed) in enumerate(zombies):
        rest = zombies[:i] + zombies[i + 1 :]
        for e in units:
            nc = vadd(consumed, e)
            if broken == "uncapped_executor" or vle(nc, amount):
                yield f"consume z{i}", s.with_(zombies=rest + [(amount, nc)], A=vadd(s.A, e))


def explore(B, broken: str | None = None, max_depth: int | None = None, max_states: int = 2_000_000):
    """Breadth-first search over reachable states.

    Returns a dict with the number of reachable states, transitions, the depth of the
    deepest shortest path, the number of distinct transition histories of length
    <= max_depth (when bounded) and the first violation with its shortest witness.
    """
    start = State.initial(B)
    parent = {start: None}
    depth = {start: 0}
    frontier = deque([start])
    transitions = 0
    violation = None
    while frontier:
        s = frontier.popleft()
        issue = check(s, B)
        if issue is not None:
            witness = []
            cur = s
            while parent[cur] is not None:
                prev, label = parent[cur]
                witness.append(label)
                cur = prev
            violation = {"issue": issue, "witness": list(reversed(witness)), "length": len(witness)}
            break
        if max_depth is not None and depth[s] >= max_depth:
            continue
        for label, t in successors(s, broken):
            transitions += 1
            if t not in parent:
                parent[t] = (s, label)
                depth[t] = depth[s] + 1
                frontier.append(t)
                if len(parent) > max_states:
                    raise RuntimeError("state budget exceeded")
    return {
        "states": len(parent),
        "transitions": transitions,
        "max_depth": max(depth.values()),
        "violation": violation,
    }


def count_histories(B, length: int, broken: str | None = None) -> int:
    """Number of distinct transition sequences of exactly `length` steps from the start."""
    layer = {State.initial(B): 1}
    for _ in range(length):
        nxt: dict = {}
        for s, mult in layer.items():
            for _label, t in successors(s, broken):
                nxt[t] = nxt.get(t, 0) + mult
        layer = nxt
    return sum(layer.values())


def fresh_allowance_growth(allowance: int, fanout: int, generations: int):
    """Processes and total allowance when every child gets a fresh allowance."""
    processes = sum(fanout**g for g in range(generations + 1))
    return {"processes": processes, "total_allowance_minted": processes * allowance, "conserved_total": allowance}
