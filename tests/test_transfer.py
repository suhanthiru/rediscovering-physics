import csv
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from random import Random

import numpy as np
import sympy as sp

from discovery.terrain import analyze
from discovery.traffic import distribution, exact_curve, join

ROOT = Path(__file__).parents[1] / "results"


def test_held_out_terrain():
    with (ROOT / "terrain" / "steps.csv").open() as src:
        rows = list(csv.DictReader(src))
    results = analyze(rows)
    assert results["steps"] == 2400
    assert results["test"] == 480
    assert results["constant_rank"] == 1
    assert results["variable_rank"] == 2
    assert results["change"]["all_max_abs_m3"] < 1e-12
    assert np.allclose(results["change"]["fit"], [1, 1, -1], atol=1e-10, rtol=0)
    assert (
        0
        < results["quantized_02mm"]["test_mean_abs_m3"]
        < results["quantized_1mm"]["test_mean_abs_m3"]
    )


def test_row_space_key():
    random = Random(815)
    pool = list(distribution("open", "broad"))
    for _ in range(25):
        sample = [r for r in random.choices(pool, k=5) if r]
        if not sample:
            continue
        spaces = set()
        for ordering in permutations(sample):
            current = ()
            for row in ordering:
                current = join(current, row)
            spaces.add(current)
        assert len(spaces) == 1
        observed = spaces.pop()
        assert len(observed) == sp.Matrix(sample).rank()
        assert sp.Matrix([*observed, *sample]).rank() == len(observed)


def test_exact_probabilities_match_stored_table():
    with (ROOT / "symbolic" / "traffic-exact.csv").open() as src:
        rows = list(csv.DictReader(src))
    for name in ["traffic", "open"]:
        for regime in ["restricted", "broad"]:
            result = list(exact_curve(name, regime))
            for trial in result:
                saved = next(
                    t
                    for t in rows
                    if t["system"] == name
                    and t["condition"] == regime
                    and t["extra"] == str(trial["extra"])
                )
                assert saved["exact_passive"] == trial["exact_passive"]
                assert saved["exact_active"] == trial["exact_active"]
                assert Fraction(trial["exact_passive"]) <= Fraction(
                    trial["exact_active"]
                )
                assert (
                    trial["histories"]
                    == (6 if regime == "restricted" else 64) ** 4 * 64 ** trial["extra"]
                )
            if regime == "restricted":
                # Four distinct one-particle moves out of four draws from six.
                assert Fraction(
                    result[1 if name == "traffic" else 2]["exact_active"]
                ) == Fraction(6 * 5 * 4 * 3, 6**4)
