import itertools

import pytest

from discovery.selection import episode
from discovery.systems import POSITIVE, SYSTEMS


@pytest.mark.parametrize("name", POSITIVE)
def test_chooser(name):
    def first(body):
        assert "Candidates" in body["prompt"]
        assert "between -3" not in body["prompt"]
        return {"response": '{"choice":0}'}

    rec = episode(SYSTEMS[name], "restricted", 3, first)
    assert rec["arms"]["model"][0]["menu"] == rec["arms"]["simple"][0]["menu"]
    assert rec["arms"]["random"][0]["menu"] == rec["arms"]["simple"][0]["menu"]
    for steps in rec["arms"].values():
        for a, b in itertools.pairwise(steps):
            assert len(a["menu"]) == 1 + len(b["menu"])
            assert not a["forced"]


def test_invalid_costs_turn():
    r = episode(SYSTEMS["orbit"], "broad", 2, lambda body: {"response": "null"})
    assert [s["outcome"] for s in r["arms"]["model"]] == ["invalid"] * 4
