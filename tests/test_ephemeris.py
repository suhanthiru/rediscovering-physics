import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

import pytest

from discovery.ephemeris import State, analyze, certificate, refute
from discovery.horizons import OUT, TARGETS, address
from discovery.systems import transition
from discovery.witness import source


@pytest.mark.parametrize("target", TARGETS)
def test_reanalyze_horizons(target):
    notes = json.loads((OUT / "source.json").read_text(encoding="utf8"))
    assert notes[target]["url"] == address(target)
    record = json.loads((OUT / "summary.json").read_text(encoding="utf8"))[target]
    data = analyze(target)
    assert data == record
    assert data["earlier"]["epochs"] + data["later"]["epochs"] == 3654
    for study in data.values():
        for box in study["boxes"].values():
            assert not box["compatible"]
            assert box["two_date_z3"] == "unsat"
            assert Q(box["largest_lower"]) - Q(box["smallest_upper"]) == 2 * Q(
                box["minimum_max_abs_defect"]
            )


def test_formal_statements_use_archived_coordinates():
    assert Path("Physics/Ephemeris.lean").read_text(encoding="utf8") == source()


def test_positive_control_on_exact_kicks():
    state = State("0", Q(1), Q(0), Q(0), Q(1))
    rows = [state]
    for i in range(1, 21):
        state = State(str(i), *transition("orbit", (*state[1:], Q(i % 3, 2), Q(1))))
        rows.append(state)
    assert {r.level for r in rows} == {1}
    for eps in (Q(0), Q("1e-7")):
        result = certificate(rows, eps)
        assert result["compatible"] and result["two_date_z3"] == "sat"
        assert Q(result["minimum_max_abs_defect"]) == 0


def test_touching_boxes_and_products_across_zero():
    # A corner of each box has all four components equal to one.
    a = State("a", Q(0), Q(0), Q(0), Q(0))
    b = State("b", Q(2), Q(2), Q(2), Q(2))
    assert not refute(a, b, Q(1))
    for coords in product((-1, 0, 1), repeat=4):
        p = State("p", *map(Q, coords))
        corners = [
            State("t", *(x + d for x, d in zip(p[1:], offsets, strict=True))).level
            for offsets in product((-1, 1), repeat=4)
        ]
        assert p.interval(Q(1)) == (min(corners), max(corners))
        with pytest.raises(ValueError):
            p.interval(Q(-1))
