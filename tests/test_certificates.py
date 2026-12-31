import copy

import pytest

from discovery.certificates import certify, verify_certificate
from discovery.symbolic import summary
from discovery.systems import SYSTEMS


@pytest.mark.parametrize("s", SYSTEMS.values(), ids=SYSTEMS.keys())
def test_dimension_and_monotonicity(s):
    cert = certify(s)
    verify_certificate(cert)
    record, _ = summary(s, "restricted", 3, len(cert["basis"]))
    assert record["active_final"] == 0
    for method in "pa":
        points = [record[f"{method}{t}"] for t in range(s.width + 1)]
        assert points == sorted(points, reverse=True)
    assert record["fixed_excess"] == record["refutations"]


def test_certificate_tampering():
    record = certify(SYSTEMS["dig"])
    for mutation in ["law", "sample", "dependent"]:
        altered = copy.deepcopy(record)
        if mutation == "law":
            altered["basis"][0][0] += 1
        elif mutation == "sample":
            altered["independent_steps"][0]["before"][1] = "9"
        else:
            altered["independent_steps"][0] = altered["independent_steps"][1]
        with pytest.raises(ValueError):
            verify_certificate(altered)
