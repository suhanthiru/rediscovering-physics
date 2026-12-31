import csv
from itertools import product
from pathlib import Path

import pytest

from discovery.expanded import CUBE, catalog, rank_row, signature
from discovery.systems import SYSTEMS, transition

ROOT = Path(__file__).parents[1] / "results/expanded"


@pytest.mark.parametrize("name", SYSTEMS.keys())
def test_full_monomial_dimensions(name):
    s = SYSTEMS[name]
    with (ROOT / "dimensions.csv").open(encoding="utf8") as f:
        expected = [r for r in csv.DictReader(f) if r["system"] == name]
    produced = [rank_row(s, n) for n in range(1, 7 if s.finite else 5)]
    assert expected == [
        {key: str(value) for key, value in row.items()} for row in produced
    ]


def test_components_and_representatives():
    rows = catalog()
    with (ROOT / "states.csv").open(encoding="utf8") as f:
        expected = list(csv.DictReader(f))
    assert expected == [{key: str(value) for key, value in row.items()} for row in rows]
    assert len(rows) == len(CUBE) == 64
    assert max(r["drain_steps"] for r in rows) == 11
    assert len({r["representative"] for r in rows}) == 9
    for a, b in product(rows, repeat=2):
        assert ((a["N"], a["J"]) == (b["N"], b["J"])) == (
            a["representative"] == b["representative"]
        )


def test_quartic_dependency_and_cubic_separation():
    for s in CUBE:
        n, j, k = signature(s)
        assert 24 * k + 12 * n * j == 24 * j + n * (n - 1) ** 2 * (n - 2)
        assert signature(transition("traffic", s)) == (n, j, k)
    assert signature(CUBE[36]) == (2, 1, 0)
    assert signature(CUBE[40]) == (2, 0, 0)
