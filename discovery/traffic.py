"""Exact observation-budget curves for the two six-cell automata.

Enumerate finite row *spaces* with integer path multiplicities instead of
enumerating all 64**10 histories. Primitive, positive-leading RREF rows
are a canonical key for a rational subspace.
"""

from __future__ import annotations

import csv
from collections import Counter
from fractions import Fraction
from functools import cache
from math import gcd
from pathlib import Path

from .systems import CONDITIONS, SYSTEMS, all_bits


def normal(row):
    scale = gcd(*row)
    if not scale:
        return ()
    if next(x for x in row if x) < 0:
        scale = -scale
    return tuple(x // scale for x in row)


def pivot(row):
    return next(i for i, v in enumerate(row) if v)


def eliminate(v, b):
    i = pivot(b)
    if v[i] == 0:
        return v
    return normal(tuple(b[i] * a - v[i] * c for a, c in zip(v, b, strict=True)))


@cache
def join(space, row):
    """Return the canonical span of a subspace with one additional row."""
    if not row:
        return space
    for other in space:
        row = eliminate(row, other)
        if not row:
            return space
    return tuple(sorted([eliminate(b, row) for b in space] + [row], key=pivot))


def distribution(name, condition):
    s = SYSTEMS[name]
    obs = all_bits(s)
    if condition == "restricted":
        obs = [o for o in obs if sum(o.point) == 1]
    return Counter(normal(tuple(map(int, o.delta))) for o in obs)


def advance(population, draw):
    result = Counter()
    for space, count in population.items():
        for row, multiplicity in draw.items():
            result[join(space, row)] += count * multiplicity
    if result.total() != population.total() * draw.total():
        raise AssertionError("lost probability mass")
    return result


def exact_curve(name, condition):
    first = distribution(name, condition)
    broad = distribution(name, "broad")
    world = ()
    for r in broad:
        world = join(world, r)
    rank = len(world)
    pop = Counter({(): 1})
    for _ in range(4):
        pop = advance(pop, first)
    rank_counts = Counter()
    for space, m in pop.items():
        rank_counts[len(space)] += m
    initial = pop.total()
    for budget in range(7):
        passive = Fraction(pop[world], pop.total())
        active = Fraction(
            sum(m for k, m in rank_counts.items() if k + budget >= rank), initial
        )
        yield {
            "system": name,
            "condition": condition,
            "extra": budget,
            "histories": pop.total(),
            "distinct_spaces": len(pop),
            "full_paths": pop[world],
            "exact_passive": str(passive),
            "exact_active": str(active),
            "passive": float(passive),
            "active": float(active),
        }
        if budget < 6:
            pop = advance(pop, broad)


def main():
    path = Path("results/symbolic/traffic-exact.csv")
    path.parent.mkdir(exist_ok=True, parents=True)
    records = []
    for name in ("traffic", "open"):
        for condition in CONDITIONS:
            records.extend(exact_curve(name, condition))
            print(records[-1], flush=True)
        join.cache_clear()
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, records[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


if __name__ == "__main__":
    main()
