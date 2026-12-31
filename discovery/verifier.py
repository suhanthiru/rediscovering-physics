"""The privileged teacher. The learner sees observations only.

Use nonlinear real arithmetic for the continuous domains, and Boolean
occupancies with integer counts for the automata. The solver query is
existential: can the candidate change on an admissible step?
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import z3

from .linear import primitive
from .systems import SYSTEMS, Observation, System, lift


@dataclass(frozen=True)
class Verdict:
    status: str
    witness: Observation | None = None
    reason: str = ""


@lru_cache(None)
def formula(name: str):
    s = SYSTEMS[name]
    if s.finite:
        p = [z3.Bool(f"bit{i}") for i in range(6)]
        current = [z3.If(b, 1, 0) for b in p]

        def next_bit(i):
            left = p[i - 1] if i or name == "traffic" else False
            right = p[(i + 1) % 6] if i < 5 or name == "traffic" else False
            return z3.Or(z3.And(left, z3.Not(p[i])), z3.And(p[i], right))

        after = [z3.If(next_bit(i), 1, 0) for i in range(6)]
        domain = []
    else:
        p = [z3.Real(f"r{i}") for i in range(len(s.variables) + len(s.knobs))]
        current = p[: len(s.variables)]
        if name in ("dig", "leak"):
            v, c, d, q, r = p[:5]
            domain = [c >= 0, d >= 0, q >= 0, v >= q, r >= 1, r <= 2]
            loss = 0
            if name == "leak":
                loss = p[5]
                domain += [loss >= 0, loss <= q]
            after = [v + (r - 1) * q - loss, c + q, d + r * q]
        elif name in ("orbit", "euler"):
            x, y, u, v, k, h = p
            domain = [k >= 0, h > 0]
            scale = 1 - h * k if name == "orbit" else 1
            after = [scale * x + h * u, scale * y + h * v, u - k * x, v - k * y]
        else:
            u, v = p[:2]
            e = p[2] if name == "impact" else 1
            domain = [u >= v]
            if name == "impact":
                domain += [e >= 0, e <= 1]
            impulse = (1 + e) * (u - v) / 3
            after = [u - 2 * impulse, v + impulse]
    delta = [
        z3.simplify(b - a, som=True)
        for a, b in zip(lift(current, s.terms), lift(after, s.terms), strict=True)
    ]
    return p, domain, delta


def _number(value):
    if z3.is_bool(value):
        return Fraction(int(z3.is_true(value)))
    if z3.is_rational_value(value):
        return value.as_fraction()
    raise ArithmeticError(f"model coordinate is not rational: {value}")


@lru_cache(maxsize=65536)
def _check(name: str, law: tuple[int, ...], timeout_ms: int):
    s = SYSTEMS[name]
    p, domain, delta = formula(name)
    residual = z3.simplify(
        sum(c * x for c, x in zip(law, delta, strict=True) if c), som=True
    )
    solver = z3.SolverFor("QF_LIA" if s.finite else "QF_NRA")
    solver.set(timeout=timeout_ms)
    solver.add(*domain)
    solver.add(residual != 0)
    decision = solver.check()
    if decision == z3.unknown:
        return Verdict("unknown", reason=solver.reason_unknown())
    if decision == z3.unsat:
        return Verdict("verified")
    model = solver.model()
    try:
        witness = s.observation(
            _number(model.eval(x, model_completion=True)) for x in p
        )
    except ArithmeticError as exc:
        return Verdict("unknown", reason=str(exc))
    if not witness.residual(law):
        raise AssertionError(
            f"spurious SMT counterexample for {s.name} at {witness.point}"
        )
    return Verdict("refuted", witness)


def check(s: System, law, *, timeout_ms=5000) -> Verdict:
    if len(law) != s.width or timeout_ms <= 0:
        raise ValueError("wrong dimension or invalid timeout")
    return _check(s.name, primitive(law), timeout_ms)
