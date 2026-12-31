"""Exploratory mixed-monomial audit, separate from the frozen dictionaries."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import combinations, product
from math import prod
from pathlib import Path

import sympy as sp

from .certificates import coefficients
from .systems import SYSTEMS, monomials, transition

OUT = Path("results/expanded")
CUBE = list(product((0, 1), repeat=6))


def terms(system, degree):
    if not system.finite:
        return monomials(len(system.variables), degree)
    return tuple(t for k in range(1, degree + 1) for t in combinations(range(6), k))


def generators(s, degree):
    """Independent polynomial predictions to compare with exact ranks."""
    if s.finite:
        raise ValueError("use the binary feature evaluation instead")
    variables = sp.symbols(s.variables)
    powers = []
    if s.name == "dig":
        V, C, D = variables
        powers = [(V + C - D) ** i for i in range(1, degree + 1)]
    if s.name == "orbit":
        x, y, u, v = variables
        powers = [(x * v - y * u) ** i for i in range(1, degree // 2 + 1)]
    if s.name in ("impact", "elastic"):
        u, v = variables
        powers = [
            (u + 2 * v) ** i * (u - v) ** (2 * j)
            for j in range(degree // 2 + 1 if s.name == "elastic" else 1)
            for i in range(degree + 1 - 2 * j)
            if i + j
        ]
    slots = {prod(variables[j] for j in t): i for i, t in enumerate(s.terms)}
    M = sp.zeros(s.width, len(powers))
    for i, expr in enumerate(powers):
        for monomial, c in sp.expand(expr).as_coefficients_dict().items():
            M[slots[monomial], i] = c
    return M


def signature(x):
    """Particle count N, cubic J and quartic K on a six-site ring."""
    d = [x[i] * x[i + 3] for i in range(3)]
    consecutive = sum(x[i] * x[i - 1] * x[i - 2] for i in range(6))
    alternating = prod(x[::2]) + prod(x[1::2])
    J = sum(d) + consecutive + alternating
    K = sum(d[i] * d[i - 1] for i in range(3))
    return sum(x), J, K


def binary_basis(name, degree):
    if name == "open":
        return []
    columns = []
    for p in range(1, degree + 1):
        columns.append([sum(x) ** p for x in CUBE])
    if degree >= 3:
        columns.append([signature(x)[1] for x in CUBE])
    if degree >= 4:
        columns.append([signature(x)[2] for x in CUBE])
    for v in columns:
        if any(v[i] != v[CUBE.index(transition(name, x))] for i, x in enumerate(CUBE)):
            raise ValueError("a binary generator changed")
    return columns


def rank_row(system, degree):
    s = replace(system, terms=terms(system, degree))
    A = coefficients(s)
    rank = sp.polys.matrices.DomainMatrix.from_Matrix(A).rank()
    if s.finite:
        columns = binary_basis(s.name, degree)
        independent = sp.Matrix(columns).rank()
        n = len(columns)
    else:
        candidates = generators(s, degree)
        n = candidates.cols
        independent = candidates.rank()
        if A * candidates != sp.zeros(A.rows, n):
            raise ValueError("coefficient mismatch")
    if independent != n or rank + n != s.width:
        raise ValueError((s.name, degree, s.width, rank, n, independent))
    return {
        "system": s.name,
        "degree": degree,
        "features": s.width,
        "rank": rank,
        "dimension": n,
    }


def walk(name, state):
    path = []
    while state not in path:
        path.append(state)
        state = transition(name, state)
    cycle = path[path.index(state) :]
    representative = min(cycle)
    return representative, path.index(representative), len(cycle)


def bits(x):
    return "".join(map(str, x))


def catalog():
    roots = defaultdict(set)
    values = defaultdict(set)
    records = []
    for s in CUBE:
        ring, n, period = walk("traffic", s)
        drain, steps, _ = walk("open", s)
        if any(drain):
            raise ValueError("nonempty open cycle")
        N, J, K = signature(s)
        roots[N, J, K].add(ring)
        values[ring].add((N, J, K))
        records.append(
            {
                "state": bits(s),
                "ring_next": bits(transition("traffic", s)),
                "open_next": bits(transition("open", s)),
                "N": N,
                "J": J,
                "K": K,
                "representative": bits(ring),
                "distance": n,
                "period": period,
                "drain_steps": steps,
            }
        )
    if not all(len(group) == 1 for group in (*roots.values(), *values.values())):
        raise ValueError("the proposed triple fails to classify the components")
    return records


def write(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    rows = []
    for s in SYSTEMS.values():
        group = [rank_row(s, d) for d in range(1, 7 if s.finite else 5)]
        print(s.name, [r["dimension"] for r in group], flush=True)
        rows.extend(group)
    records = catalog()
    write(OUT / "dimensions.csv", rows)
    write(OUT / "states.csv", records)
    print("component sizes", Counter(r["representative"] for r in records))
    print("distance table", [r["distance"] for r in records])
    print("maximum time to empty", max(r["drain_steps"] for r in records))


if __name__ == "__main__":
    main()
