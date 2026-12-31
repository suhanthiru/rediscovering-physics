import copy
import json

import pytest

from discovery.analysis import ROOT, analyze, sign_test
from discovery.archive import read, validate_record
from discovery.noise import curves
from discovery.systems import SYSTEMS


def test_offline_and_tamper():
    original = next(read("direct"))
    validate_record(original, False)
    for field in ("prompt", "outcome", "witness"):
        modified = copy.deepcopy(original)
        modified["arms"]["fixed"][0][field] = {}
        with pytest.raises((ValueError, KeyError)):
            validate_record(modified, False)
    validate_record(next(read("selection")), True)


def test_summary_from_raw_trials():
    output, rows = analyze()
    assert len(rows) == 1080
    assert json.loads((ROOT / "summary.json").read_text()) == output
    assert sign_test(1, 5) == 0.21875
    assert sign_test(0, 0) == 1


def test_noisy_fit_has_no_exact_guarantee():
    curve = list(curves(SYSTEMS["traffic"], 0, [[1] * 6]))
    assert curve[0]["numerical_nullity"] == 1
    assert curve[0]["max_angle_deg"] < 1e-9
    assert curve[-1]["numerical_nullity"] == 0
