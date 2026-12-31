import json

import pytest

from discovery.agents import ARMS, parse, trial
from discovery.systems import SYSTEMS


def test_blinding_budget_and_counterexample():
    calls = []

    def generate(body):
        calls.append(body)
        return {"response": json.dumps({"c": [1, 0, 0, 0, 0, 0]})}

    record = trial("dummy", SYSTEMS["dig"], "restricted", 2, generate)
    assert len(calls) == 10
    assert len({t[0]["prompt"] for t in record["arms"].values()}) == 1
    assert all("dig" not in c["prompt"] and "swell" not in c["prompt"] for c in calls)
    assert len({t["prompt"] for t in record["arms"]["fixed"]}) == 1
    for t in record["arms"]["counterexample"][:-1]:
        assert t["addition"] == t["witness"]
    assert all(len(record["arms"][a]) == 4 for a in ARMS)


def test_reorder_and_early_stop():
    assert parse('{"c":[2,-2,0]}', [2, 0, 1]) == (1, 0, -1)
    replies = iter([{"response": '{"c":[1,1,1,1,1,1]}'}])
    trial_record = trial(
        "dummy", SYSTEMS["traffic"], "broad", 0, lambda req: next(replies)
    )
    assert all(
        len(t) == 1 and t[0]["outcome"] == "verified"
        for t in trial_record["arms"].values()
    )


@pytest.mark.parametrize(
    "answer",
    [
        "{}",
        '{"c":[0,0]}',
        '{"c":[1.0,1]}',
        '{"c":[4,0]}',
        '{"c":[true,2]}',
        '{"c":[2]}',
        "malformed",
    ],
)
def test_bad_answer(answer):
    with pytest.raises(ValueError):
        parse(answer, [1, 0])
