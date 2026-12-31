import json
from copy import deepcopy

import pytest

from discovery.audit import BASE, read, replay


def test_corrupt_evidence_rejected():
    first = next(read())
    truth = json.loads(
        (BASE.parent / "certificates" / "dig.json").read_text(encoding="utf8")
    )
    expected = replay(first, truth)
    assert expected["refutations"] == 1 and expected["active_final"] == 0
    for key in ["initial", "passive_rows", "trace", "basis"]:
        bad = deepcopy(first)
        bad[key].pop()
        with pytest.raises(ValueError):
            replay(bad, truth)
    bad = deepcopy(first)
    bad["trace"][0]["residual"] = "0"
    with pytest.raises(ValueError, match="residual"):
        replay(bad, truth)
    bad = deepcopy(first)
    bad["trace"][0]["witness"]["after"][1] = "-5"
    with pytest.raises(ValueError, match="replay"):
        replay(bad, truth)
