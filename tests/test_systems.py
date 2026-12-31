from fractions import Fraction as Q
from random import Random

import pytest
import sympy as sp
import z3

from discovery.linear import Fit, primitive, render
from discovery.search import discover
from discovery.systems import CONDITIONS, SYSTEMS, all_bits, initial, sample
from discovery.verifier import check, formula


@pytest.mark.parametrize("s", SYSTEMS.values(), ids=SYSTEMS.keys())
def test_smt_and_simulator_agree_coordinatewise(s):
    rng = Random(5407)
    cases = all_bits(s) if s.finite else [sample(s, rng) for _ in range(25)]
    p, domain, delta = formula(s.name)
    for obs in cases:
        subst = [
            (var, z3.BoolVal(bool(x)) if s.finite else z3.RealVal(str(x)))
            for var, x in zip(p, obs.point, strict=True)
        ]
        assert all(z3.is_true(z3.simplify(z3.substitute(c, *subst))) for c in domain)
        assert all(
            z3.is_true(z3.simplify(z3.substitute(expr, *subst) == z3.RealVal(str(val))))
            for expr, val in zip(delta, obs.delta, strict=True)
        )


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("dig", ["V + C - D"]),
        ("leak", []),
        ("orbit", ["x*v - y*u"]),
        ("euler", []),
        ("elastic", ["u + 2*v", "u*u + 2*v*v"]),
        ("impact", ["u + 2*v"]),
        ("traffic", ["a + b + c + d + e + f"]),
        ("open", []),
    ],
)
def test_full_recovery_and_progress(name, expected):
    s = SYSTEMS[name]
    for condition in CONDITIONS:
        for seed in (0, 1):
            observations = initial(s, condition, seed)
            laws, trace = discover(s, observations)
            assert sorted(render(s, law) for law in laws) == sorted(expected)
            rows = [o.delta for o in observations]
            for step in trace:
                if step["status"] == "refuted":
                    o = s.observation(step["witness"]["point"])
                    assert str(o.residual(step["law"])) == step["residual"]
                    assert o.residual(step["law"])
                    rows.append(o.delta)
            assert sp.Matrix(rows).rank() + len(laws) == s.width


def test_wrong_angular_momentum_integrator():
    s = SYSTEMS["orbit"]
    c = [int(t == "x*v") - int(t == "y*u") for t in s.features]
    assert check(s, c).status == "verified"
    assert check(SYSTEMS["euler"], c).status == "refuted"


def test_impact_energy_changes_outside_elastic_case():
    c = (0, 0, 1, 2, 0, 0)
    assert check(SYSTEMS["elastic"], c).status == "verified"
    assert check(SYSTEMS["impact"], c).witness.residual(c) < 0


def test_bit_boundary_and_validation():
    for name in ["traffic", "open"]:
        examples = all_bits(SYSTEMS[name])
        assert len(examples) == 64
        assert all(b in (0, 1) for o in examples for b in o.after)
        assert all(
            sum(o.delta) == (-o.point[-1] if name == "open" else 0) for o in examples
        )
    for p in [(1, 0, 0, 3, 1), (0, 0, 0, 0, 3), (0, 0, 0, 1)]:
        with pytest.raises(ValueError):
            SYSTEMS["dig"].observation(p)


def test_rref_normalization_and_zero_guard():
    assert primitive([-Q(1, 9), Q(2, 3)]) == (1, -6)
    with pytest.raises(ValueError):
        check(SYSTEMS["dig"], [0] * 6)
    rng = Random(586)
    for width in range(2, 10):
        f = Fit(width)
        rows = []
        for _ in range(width + 1):
            row = [rng.randint(-3, 3) for _ in range(width)]
            f.add(row)
            rows.append(row)
            mat = sp.Matrix(rows)
            assert f.rank == mat.rank()
            assert len(f.basis()) == width - f.rank
            assert all((mat * sp.Matrix(c)).is_zero_matrix for c in f.basis())
