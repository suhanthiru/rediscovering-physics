"""The observation interface. No solver or target-law table is used here.

A step is specified by its current state and its exogenous parameters.
Coordinates and features are exact. Real-valued systems are sampled at
rational points. The teacher has a separate encoding in verifier.py.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from random import Random


def monomials(n: int, degree: int, *, additive: bool = False) -> tuple:
    return tuple(
        term
        for k in range(1, degree + 1)
        for term in combinations_with_replacement(range(n), k)
        if not additive or len(set(term)) == 1
    )


def lift(state, terms):
    from math import prod

    return tuple(prod(state[i] for i in term) for term in terms)


@dataclass(frozen=True)
class System:
    name: str
    variables: tuple[str, ...]
    knobs: tuple[str, ...]
    terms: tuple[tuple[int, ...], ...]

    @property
    def features(self) -> tuple[str, ...]:
        return tuple("*".join(self.variables[i] for i in t) for t in self.terms)

    @property
    def width(self) -> int:
        return len(self.terms)

    @property
    def finite(self) -> bool:
        return self.name in ("traffic", "open")

    def observation(self, point: Iterable) -> Observation:
        point = tuple(Q(x) for x in point)
        assert_valid(self, point)
        state = point[: len(self.variables)]
        following = transition(self.name, point)
        a, b = lift(state, self.terms), lift(following, self.terms)
        return Observation(point, a, b)


@dataclass(frozen=True, slots=True)
class Observation:
    point: tuple[Q, ...]
    before: tuple[Q, ...]
    after: tuple[Q, ...]

    @property
    def delta(self) -> tuple[Q, ...]:
        return tuple(y - x for x, y in zip(self.before, self.after, strict=True))

    def residual(self, law) -> Q:
        return sum((c * x for c, x in zip(law, self.delta, strict=True)), Q(0))

    def record(self) -> dict:
        return {
            key: list(map(str, getattr(self, key)))
            for key in ("point", "before", "after")
        }


def _system(name, labels, knobs, degree, additive=False):
    variables = tuple(labels.split())
    return System(
        name,
        variables,
        tuple(knobs.split()),
        monomials(len(variables), degree, additive=additive),
    )


SYSTEMS = {
    s.name: s
    for s in (
        _system("dig", "V C D", "cut swell", 2, True),
        _system("orbit", "x y u v", "kick dt", 2),
        _system("elastic", "u v", "", 3, True),
        _system("impact", "u v", "e", 3, True),
        _system("traffic", "a b c d e f", "", 1),
        _system("leak", "V C D", "cut swell spill", 2, True),
        _system("euler", "x y u v", "kick dt", 2),
        _system("open", "a b c d e f", "", 1),
    )
}
POSITIVE = ("dig", "orbit", "elastic", "impact", "traffic")
CONDITIONS = ("restricted", "broad")


def assert_valid(s: System, p: tuple[Q, ...]) -> None:
    if len(p) != len(s.variables) + len(s.knobs):
        raise ValueError("point length does not match the system")
    if s.name in ("dig", "leak"):
        v, c, d, q, r, *spill = p
        ok = v >= q >= 0 and c >= 0 and d >= 0 and 1 <= r <= 2 and 0 <= sum(spill) <= q
    elif s.name in ("orbit", "euler"):
        ok = p[4] >= 0 and p[5] > 0
    elif s.name in ("elastic", "impact"):
        ok = p[0] >= p[1] and (len(p) == 2 or 0 <= p[2] <= 1)
    else:
        ok = all(x in (0, 1) for x in p)
    if not ok:
        raise ValueError(f"outside the {s.name} domain: {p}")


def transition(name: str, p: tuple[Q, ...]) -> tuple[Q, ...]:
    if name in ("dig", "leak"):
        v, c, d, cut, swell, *loss = p
        loose = cut * swell
        return v - cut + loose - sum(loss), c + cut, d + loose
    if name in ("orbit", "euler"):
        x, y, u, v, kick, dt = p
        a, b = u - kick * x, v - kick * y
        drift = (a, b) if name == "orbit" else (u, v)
        return x + dt * drift[0], y + dt * drift[1], a, b
    if name in ("elastic", "impact"):
        u, v, *e = p
        # Compute via center-of-mass velocity and the post-impact separation speed.
        center = (u + 2 * v) / 3
        separation = (e[0] if e else 1) * (u - v)
        return center - 2 * separation / 3, center + separation / 3
    # Synchronous bit traffic. A particle exits an open right boundary.
    target = list(p)
    for i, value in enumerate(p):
        j = (i + 1) % len(p)
        if value and j == 0 and name == "open":
            target[i] -= 1
        elif value and not p[j]:
            target[i] -= 1
            target[j] += 1
    return tuple(target)


def sample(s: System, rng: Random, condition: str = "broad") -> Observation:
    if condition not in CONDITIONS:
        raise ValueError(condition)
    narrow = condition == "restricted"
    if s.name in ("dig", "leak"):
        cut = rng.randint(1, 6)
        swell = Q(5, 4) if narrow else Q(rng.randint(4, 8), 4)
        p = [rng.randint(6, 24), rng.randint(0, 10), rng.randint(0, 12), cut, swell]
        if s.name == "leak":
            p.append(0 if narrow else rng.randint(0, cut))
    elif s.name in ("orbit", "euler"):
        p = [rng.randint(-4, 4) for _ in range(4)]
        p.extend([0 if narrow else rng.randint(0, 3), rng.choice((1, 2))])
    elif s.name in ("elastic", "impact"):
        if narrow and s.name == "elastic":
            speed = rng.randint(1, 5)
            p = [2 * speed, -speed]
        else:
            p = sorted([rng.randint(-6, 6), rng.randint(-6, 6)], reverse=True)
        if s.name == "impact":
            p.append(1 if narrow else Q(rng.randint(0, 4), 4))
    elif narrow:
        p = [0] * 6
        p[rng.randrange(6)] = 1
    else:
        p = [rng.randrange(2) for _ in range(6)]
    return s.observation(p)


def initial(s: System, condition: str, seed: int) -> list[Observation]:
    r = Random(f"initial/{s.name}/{condition}/{seed}")
    return [sample(s, r, condition) for _ in range(4)]


def all_bits(s: System):
    if not s.finite:
        raise ValueError(s.name)
    return [s.observation(p) for p in product((0, 1), repeat=len(s.variables))]
