"""Validate proof dependencies and compare the finite Lean model with the archive."""

import csv
import gzip
import json
import re
from fractions import Fraction
from pathlib import Path

base = Path(__file__).resolve().parents[1]
allowed = {"propext", "Classical.choice", "Quot.sound"}
targets = {
    line.strip().split()[-1]
    for line in (base / "Audit.lean").read_text(encoding="utf8").splitlines()
    if line.startswith("#print axioms ")
}
seen = set()
for line in (base / "build/audit.txt").read_text(encoding="utf8").splitlines():
    match = re.fullmatch(
        r"'(Physics\.[\w.]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",
        line,
    )
    if not match:
        raise ValueError(line)
    name, axioms = match.groups()
    if name in seen or (axioms and not set(axioms.split(", ")) <= allowed):
        raise ValueError(line)
    seen.add(name)
if seen != targets or len(seen) != 70:
    raise ValueError("unexpected list of theorem dependencies")

with (base / "results/expanded/states.csv").open(encoding="utf8") as f:
    reference = list(csv.DictReader(f))
with (base / "build/traffic.csv").open(encoding="utf8") as f:
    actual = [[int(x) for x in line] for line in csv.reader(f)]
if len(reference) != 64:
    raise ValueError("incomplete state archive")
for row, observed in zip(reference, actual, strict=True):
    expected = [
        int(
            row[k],
            2 if k in ("state", "ring_next", "open_next", "representative") else 10,
        )
        for k in [
            "state",
            "ring_next",
            "open_next",
            "N",
            "J",
            "K",
            "representative",
            "distance",
        ]
    ]
    if expected != observed:
        raise ValueError((row["state"], expected, observed))

# Check the observable in the proof against the actual worked trial. A
# matching residual alone would not rule out a permutation of the features.
with gzip.open(base / "results/symbolic/trials.jsonl.gz", "rt", encoding="utf8") as f:
    (trial,) = [
        t
        for t in map(json.loads, f)
        if (t["system"], t["condition"], t["seed"]) == ("impact", "restricted", 0)
    ]
guess, verified = trial["trace"]
if (guess["status"], verified["status"], guess["rank"], verified["rank"]) != (
    "refuted",
    "verified",
    4,
    5,
):
    raise ValueError("unexpected worked trace")
expected_rows = [
    [
        Fraction(b) - Fraction(a)
        for a, b in zip(step["before"], step["after"], strict=True)
    ]
    for step in [*trial["initial"], guess["witness"]]
]
expected_rows.extend([guess["law"], verified["law"], [Fraction(guess["residual"])]])
with (base / "build/worked.csv").open(encoding="utf8") as f:
    worked = [[Fraction(x) for x in line] for line in csv.reader(f)]
if worked != expected_rows:
    raise ValueError("the formal impact example does not reproduce the archived trial")
print(
    f"Checked {len(seen)} theorem dependencies, {len(actual)} state encodings "
    "and the complete five-row collision example."
)
