"""Run the fixed and passive baselines beside active exact synthesis."""

from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path
from random import Random

from .certificates import certify
from .linear import Fit
from .search import discover
from .systems import CONDITIONS, SYSTEMS, initial, sample


def summary(s, condition, seed, dimension):
    observations = initial(s, condition, seed)
    extra = Random(f"extra/{s.name}/{condition}/{seed}")
    holdout = Random(f"test/{s.name}/{condition}/{seed}")
    test = [sample(s, holdout) for _ in range(32)]
    passive = Fit(s.width)
    for o in observations:
        passive.add(o.delta)
    initial_defect = s.width - passive.rank - dimension
    frozen = passive.basis()
    laws, trace = discover(s, observations)
    if len(laws) != dimension:
        raise AssertionError("discovery disagrees with the independent certificate")
    witnesses = [step for step in trace if step["status"] == "refuted"]
    if len(witnesses) != initial_defect:
        raise AssertionError("rank-increase bound violated")
    if any(o.residual(c) for c in laws for o in test):
        raise AssertionError("verified basis failed out of sample")
    record = {
        "system": s.name,
        "condition": condition,
        "seed": seed,
        "width": s.width,
        "true_dim": dimension,
        "fixed_excess": initial_defect,
        "fixed_first_misses": sum(bool(o.residual(frozen[0])) for o in test)
        if frozen
        else 0,
        "refutations": len(witnesses),
        "queries": len(trace),
    }
    active = Fit(s.width)
    for o in observations:
        active.add(o.delta)
    passive_rows = []
    for t in range(s.width + 1):
        # Both estimates can be read at every point on the acquisition curve.
        # Once the active arm proves its entire space, its estimate stays fixed.
        record[f"p{t}"] = s.width - passive.rank - dimension
        record[f"a{t}"] = s.width - active.rank - dimension
        if record[f"p{t}"] < 0 or record[f"a{t}"] < 0:
            raise AssertionError("an exact row eliminated a genuine invariant")
        if t < s.width:
            row = sample(s, extra)
            passive_rows.append(row.record())
            passive.add(row.delta)
        if t < len(witnesses):
            active.add(s.observation(witnesses[t]["witness"]["point"]).delta)
    record["passive_final"] = s.width - passive.rank - dimension
    record["active_final"] = s.width - active.rank - dimension
    audit = {
        "system": s.name,
        "condition": condition,
        "seed": seed,
        "initial": [o.record() for o in observations],
        "basis": laws,
        "fixed_basis": frozen,
        "trace": trace,
        "passive_rows": passive_rows,
    }
    return record, audit


def main():
    out = Path("results/symbolic")
    out.mkdir(exist_ok=True, parents=True)
    rows = []
    with gzip.GzipFile(
        filename=str(out / "trials.jsonl.gz"), mode="wb", mtime=0
    ) as log:
        for s in SYSTEMS.values():
            dim = len(certify(s)["basis"])
            for condition in CONDITIONS:
                for seed in range(32):
                    result, audit = summary(s, condition, seed, dim)
                    rows.append(result)
                    log.write(
                        (json.dumps(audit, separators=(",", ":")) + "\n").encode()
                    )
            recent = rows[-64:]
            print(
                s.name,
                "complete (fixed, passive, active)",
                [
                    sum(t[key] == 0 for t in recent)
                    for key in ("fixed_excess", "passive_final", "active_final")
                ],
                flush=True,
            )
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (out / "recovery.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
