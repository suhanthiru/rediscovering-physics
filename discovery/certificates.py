"""Independent upper and lower bounds on invariant-space dimension.

For continuous systems match coefficients symbolically. For finite systems
check every point. A finite set of admissible observations bounds the
dimension from above, independently of the hidden-law search trajectory.
"""

from __future__ import annotations

import json
from itertools import product
from pathlib import Path

import sympy as sp

from .linear import Fit, primitive, render
from .systems import SYSTEMS, all_bits, lift
from .verifier import check


def coefficients(s):
    if s.finite:
        return sp.Matrix([o.delta for o in all_bits(s)])
    p = sp.symbols(s.variables + s.knobs)
    if s.name in ("dig", "leak"):
        volume, cut_total, deposit_total, q, r, *loss = p
        net = (r - 1) * q - sum(loss)
        nxt = (volume + net, cut_total + q, deposit_total + r * q)
    elif s.name in ("orbit", "euler"):
        x, y, u, v, k, h = p
        r = sp.Matrix([x, y])
        vel = sp.Matrix([u, v])
        v1 = vel - k * r
        drift = v1 if s.name == "orbit" else vel
        nxt = tuple(r + h * drift) + tuple(v1)
    else:
        u, v, *restitution = p
        e = restitution[0] if restitution else 1
        # Solve the impulse equations explicitly for the outgoing velocities.
        nxt = (((1 - 2 * e) * u + (2 + 2 * e) * v) / 3, ((1 + e) * u + (2 - e) * v) / 3)
    polys = [
        sp.Poly(y - x, *p).as_dict()
        for x, y in zip(lift(p, s.terms), lift(nxt, s.terms), strict=True)
    ]
    terms = sorted(set().union(*(p.keys() for p in polys)))
    return sp.Matrix([[p.get(t, 0) for p in polys] for t in terms])


def points(s):
    """Small integer points for readable completeness certificates."""
    if s.finite:
        yield from all_bits(s)
    elif s.name in ("dig", "leak"):
        for p in product(range(1, 4), range(3), range(3), [1], (1, 2)):
            for loss in [0, 1] if s.name == "leak" else [0]:
                yield s.observation(p + ((loss,) if s.name == "leak" else ()))
    elif s.name in ("orbit", "euler"):
        for p in product((0, 1, -1), repeat=4):
            for k, h in [(0, 1), (1, 1), (1, 2)]:
                yield s.observation(p + (k, h))
    else:
        for v in (0, 1, -1, 2):
            for diff in (3, 6, 9):
                for k in [0, 1] if s.name == "impact" else [1]:
                    yield s.observation(
                        (v + diff, v) + ((k,) if s.name == "impact" else ())
                    )


def certify(s):
    matrix = coefficients(s)
    basis = [primitive(col) for col in matrix.nullspace()]
    for law in basis:
        if check(s, law).status != "verified":
            raise AssertionError("Z3 disagreed with symbolic coefficient matching")
    fit = Fit(s.width)
    witnesses = []
    for observation in points(s):
        if fit.add(observation.delta):
            witnesses.append(observation.record())
        if fit.rank + len(basis) == s.width:
            break
    if fit.rank + len(basis) != s.width or fit.rank != matrix.rank():
        raise AssertionError("incomplete rank certificate")
    return {
        "name": s.name,
        "domain": "all 64 configurations" if s.finite else "polynomial",
        "features": list(s.features),
        "rank": fit.rank,
        "basis": [list(c) for c in basis],
        "laws": [render(s, c) for c in basis],
        "independent_steps": witnesses,
    }


def verify_certificate(record):
    s = SYSTEMS[record["name"]]
    if record["features"] != list(s.features):
        raise ValueError("feature mismatch")
    rows = []
    for step in record["independent_steps"]:
        obs = s.observation(step["point"])
        if obs.record() != step:
            raise ValueError("incorrect replay")
        rows.append(obs.delta)
    if not len(rows) == record["rank"] == sp.Matrix(rows).rank():
        raise ValueError("dependent row witness")
    basis = record["basis"]
    if len(rows) + len(basis) != s.width or sp.Matrix(basis).rank() != len(basis):
        raise ValueError("incomplete basis")
    if record["laws"] != [render(s, c) for c in basis]:
        raise ValueError("incorrect displayed law")
    matrix = coefficients(s)
    for law in basis:
        if (
            not (matrix * sp.Matrix(law)).is_zero_matrix
            or check(s, law).status != "verified"
        ):
            raise ValueError("invalid law")


def main():
    directory = Path("results/certificates")
    directory.mkdir(exist_ok=True, parents=True)
    for s in SYSTEMS.values():
        record = certify(s)
        verify_certificate(record)
        (directory / (s.name + ".json")).write_text(
            json.dumps(record, indent=2) + "\n", encoding="utf8"
        )
        print(s.name, record["rank"], record["laws"])


if __name__ == "__main__":
    main()
