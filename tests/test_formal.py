from pathlib import Path

import pytest

from discovery.formal import theorem
from discovery.systems import SYSTEMS


@pytest.mark.parametrize("s", SYSTEMS.values(), ids=SYSTEMS.keys())
def test_lean_proof_matches_current_dictionary(s):
    root = Path(__file__).parents[1]
    assert (root / "Physics" / "Complete" / (s.name.capitalize() + ".lean")).read_text(
        encoding="utf8"
    ) == theorem(s)
