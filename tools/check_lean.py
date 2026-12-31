"""Validate proof dependencies and compare the finite Lean model with the archive."""

import csv
import re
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
if seen != targets or len(seen) != 62:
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
print(f"Checked {len(seen)} theorem dependencies and {len(actual)} state encodings.")
