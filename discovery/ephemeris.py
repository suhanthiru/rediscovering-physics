"""Try to falsify a projected orbital invariant, allowing bounded reporting error."""

from __future__ import annotations

import csv
import gzip
import json
import math
from datetime import timedelta
from fractions import Fraction as Q
from itertools import pairwise, product
from typing import NamedTuple

import z3

from .horizons import COUNT, FIELDS, OUT, START, TARGETS

TOLERANCES = ("1e-12", "1e-7")
SPLIT = "2020-01-01"


class State(NamedTuple):
    date: str
    x: Q
    y: Q
    u: Q
    v: Q

    @property
    def level(self):
        return self.x * self.v - self.y * self.u

    def interval(self, eps):
        if eps < 0:
            raise ValueError("negative component tolerance")
        # Each product uses disjoint coordinates. Each extremum is attained
        # at a corner. All intermediate levels follow by continuity.
        a = extremes(self.x, self.v, eps)
        b = extremes(self.y, self.u, eps)
        return a[0] - b[1], a[1] - b[0]


def extremes(x, y, eps):
    values = [(x + i) * (y + j) for i, j in product((-eps, eps), repeat=2)]
    return min(values), max(values)


def load(target):
    if target not in TARGETS:
        raise ValueError(target)
    result = []
    with gzip.open(OUT / f"{target}.csv.gz", "rt", encoding="ascii") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames) != FIELDS:
            raise ValueError("wrong table columns")
        for i, row in enumerate(reader):
            if row["tdb"] != str(START + timedelta(days=i)):
                raise ValueError("out-of-order or skipped epoch")
            result.append(
                State(row["tdb"], *(Q(row[k]) for k in ("x", "y", "vx", "vy")))
            )
    if len(result) != COUNT:
        raise ValueError("wrong epoch count")
    return result


def refute(a, b, eps):
    """Independent check on the original eight real variables, without intervals."""
    solver = z3.SolverFor("QF_NRA")
    solver.set(timeout=10000)

    def level(row, name):
        x, y, u, v = values = z3.Reals(f"{name}_x {name}_y {name}_u {name}_v")
        for term, val in zip(values, row[1:], strict=True):
            solver.add(term >= str(val - eps), term <= str(val + eps))
        return x * v - y * u

    solver.add(level(a, "high") == level(b, "low"))
    outcome = solver.check()
    if outcome == z3.unknown:
        raise RuntimeError(solver.reason_unknown())
    return outcome == z3.unsat


def certificate(states, eps):
    bounds = [r.interval(eps) for r in states]
    high = max(range(len(states)), key=lambda i: bounds[i][0])
    low = min(range(len(states)), key=lambda i: bounds[i][1])
    lower, upper = bounds[high][0], bounds[low][1]
    incompatible = lower > upper
    if incompatible != refute(states[high], states[low], eps):
        raise AssertionError(
            "real arithmetic and rational interval calculation disagree"
        )
    return {
        "compatible": not incompatible,
        "largest_lower_date": states[high].date,
        "smallest_upper_date": states[low].date,
        "largest_lower": str(lower),
        "smallest_upper": str(upper),
        "center": str((lower + upper) / 2),
        "minimum_max_abs_defect": str(max(Q(0), (lower - upper) / 2)),
        "two_date_z3": "unsat" if incompatible else "sat",
    }


def metrics(rows):
    L = [r.level for r in rows]
    mean = sum(L) / len(L)
    daily = [(b - a) / mean for a, b in pairwise(L)]
    return {
        "start": rows[0].date,
        "end": rows[-1].date,
        "epochs": len(L),
        "mean": float(mean),
        "range_ppm": float((max(L) - min(L)) / abs(mean) * 10**6),
        "daily_rms_ppm": math.sqrt(float(sum(x * x for x in daily) / len(daily))) * 1e6,
        "boxes": {e: certificate(rows, Q(e)) for e in TOLERANCES},
    }


def analyze(target):
    rows = load(target)
    return {
        "full": metrics(rows),
        "earlier": metrics([r for r in rows if r.date < SPLIT]),
        "later": metrics([r for r in rows if r.date >= SPLIT]),
    }


def main():
    result = {}
    for target in TARGETS:
        result[target] = analyze(target)
        for period, r in result[target].items():
            print(
                target,
                period,
                r["epochs"],
                r["range_ppm"],
                r["daily_rms_ppm"],
                [k["two_date_z3"] for k in r["boxes"].values()],
                flush=True,
            )
    (OUT / "summary.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
