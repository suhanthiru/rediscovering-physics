"""Exact symbolic regression in a supplied monomial dictionary."""

from fractions import Fraction as Q
from math import gcd, lcm


def primitive(values):
    """Fix orientation and scale without introducing floating-point rounding."""
    row = [Q(x) for x in values]
    multiplier = lcm(*(x.denominator for x in row))
    scaled = [int(x * multiplier) for x in row]
    divisor = gcd(*scaled)
    if not divisor:
        raise ValueError("the zero polynomial is inadmissible")
    if next(x for x in scaled if x) < 0:
        divisor *= -1
    return tuple(x // divisor for x in scaled)


class Fit:
    """Incremental rational RREF with an explicit ambient dimension."""

    def __init__(self, width):
        self.width = width
        self._pivot = {}

    @property
    def rank(self):
        return len(self._pivot)

    def add(self, values):
        row = list(map(Q, values))
        if len(row) != self.width:
            raise ValueError("row length mismatch")
        for i, basis in self._pivot.items():
            if row[i]:
                row = [x - row[i] * y for x, y in zip(row, basis, strict=True)]
        i = next((k for k, x in enumerate(row) if x), None)
        if i is None:
            return False
        row = [x / row[i] for x in row]
        for j, basis in self._pivot.items():
            if basis[i]:
                self._pivot[j] = [
                    x - basis[i] * y for x, y in zip(basis, row, strict=True)
                ]
        self._pivot[i] = row
        return True

    def basis(self):
        """One candidate per free column. Simpler candidates are queried first."""
        laws = []
        for i in range(self.width):
            if i in self._pivot:
                continue
            vector = [Q(0)] * self.width
            vector[i] = Q(1)
            for p, row in self._pivot.items():
                vector[p] = -row[i]
            laws.append(primitive(vector))
        return sorted(
            laws, key=lambda v: (sum(bool(x) for x in v), sum(map(abs, v)), v)
        )


def render(s, law):
    parts = []
    for c, name in zip(law, s.features, strict=True):
        if not c:
            continue
        sign = " - " if c < 0 else " + "
        parts.append(sign + (str(abs(c)) + "*" if abs(c) != 1 else "") + name)
    return "".join(parts).removeprefix(" + ").removeprefix(" ")
