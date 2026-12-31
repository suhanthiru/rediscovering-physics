"""Independently reconstruct all published exact discovery trials, entirely offline.

This checker never calls the learner or its incremental solver. It recomputes
kernels using SymPy, checks each claimed refutation in the concrete simulator,
and replays universal checks using the independent symbolic transition.
"""

from __future__ import annotations

import csv
import gzip
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

import sympy as sp

from .certificates import verify_certificate
from .linear import primitive
from .systems import CONDITIONS, SYSTEMS, initial, sample
from .verifier import check

BASE = Path("results/symbolic")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def kernel(rows):
    matrix = sp.Matrix([o.delta for o in rows])
    vectors = [list(primitive(col)) for col in matrix.nullspace()]
    return sorted(vectors, key=lambda v: (sum(bool(c) for c in v), sum(map(abs, v)), v))


def replay(item, truth):
    name, regime, seed = item["system"], item["condition"], item["seed"]
    s = SYSTEMS[name]
    d = s.width
    k = len(truth["basis"])
    require(truth["name"] == name, "certificate system")
    active = initial(s, regime, seed)
    require(item["initial"] == [o.record() for o in active], "initial draw")
    passive = active.copy()
    basis = kernel(active)
    require(basis == item["fixed_basis"], "initial null space")
    initial_excess = len(basis) - k
    out = {
        "system": name,
        "condition": regime,
        "seed": seed,
        "width": d,
        "true_dim": k,
        "fixed_excess": initial_excess,
        "queries": len(item["trace"]),
    }

    seen = []
    excess = [initial_excess]
    for step in item["trace"]:
        c = next((b for b in basis if b not in seen), None)
        require(c is not None and step["law"] == c, "basis proposal order")
        require(step["rank"] == d - len(basis), "query rank")
        if step["status"] == "verified":
            require(check(s, c).status == "verified", "unverified identity")
            seen.append(c)
        else:
            require(step["status"] == "refuted", "inconclusive status")
            o = s.observation(step["witness"]["point"])
            require(o.record() == step["witness"], "observation does not replay")
            require(
                o.residual(c) != 0 and str(o.residual(c)) == step["residual"],
                "bad residual",
            )
            active.append(o)
            basis = kernel(active)
            require(len(basis) - k == excess[-1] - 1, "wrong rank increment")
            excess.append(len(basis) - k)

    require(
        basis == item["basis"] and all(c in seen for c in basis), "missing final check"
    )
    require(
        len(basis) == k and sp.Matrix([*basis, *truth["basis"]]).rank() == k,
        "wrong span",
    )
    out["refutations"] = len(excess) - 1
    rng = Random(f"extra/{name}/{regime}/{seed}")
    require(len(item["passive_rows"]) == d, "passive budget")
    for t in range(d + 1):
        out[f"a{t}"] = excess[min(t, len(excess) - 1)]
        out[f"p{t}"] = len(kernel(passive)) - k
        if t < d:
            row = sample(s, rng)
            require(item["passive_rows"][t] == row.record(), "passive draw")
            passive.append(row)
    out.update(active_final=out[f"a{d}"], passive_final=out[f"p{d}"])
    rng = Random(f"test/{name}/{regime}/{seed}")
    test = [sample(s, rng) for _ in range(32)]
    frozen = item["fixed_basis"]
    out["fixed_first_misses"] = (
        sum(bool(o.residual(frozen[0])) for o in test) if frozen else 0
    )
    require(not any(o.residual(c) for o in test for c in basis), "holdout violation")
    return out


def read():
    with gzip.open(BASE / "trials.jsonl.gz", "rt", encoding="utf8") as f:
        yield from map(json.loads, f)


def compare(records, table):
    expected = set(product(SYSTEMS, CONDITIONS, range(32)))
    cert = {}
    for s in SYSTEMS:
        cert[s] = json.loads(
            (BASE.parent / "certificates" / f"{s}.json").read_text(encoding="utf8")
        )
        verify_certificate(cert[s])
    saved = {}
    for r in table:
        key = (r["system"], r["condition"], int(r["seed"]))
        require(key not in saved, f"duplicate row {key}")
        saved[key] = {k: v for k, v in r.items() if v != ""}
    require(set(saved) == expected, "incomplete design table")
    totals = Counter()
    for item in records:
        key = item["system"], item["condition"], item["seed"]
        require(key in expected, f"duplicate or unexpected {key}")
        expected.remove(key)
        record = replay(item, cert[key[0]])
        require(
            {k: str(v) for k, v in record.items()} == saved[key],
            f"CSV mismatch at {key}",
        )
        totals["trials"] += 1
        for k in ("fixed_excess", "passive_final", "active_final"):
            totals[k + "_zero"] += record[k] == 0
        for k in ("refutations", "queries"):
            totals[k] += record[k]
    require(not expected, f"{len(expected)} missing trials")
    return dict(totals)


def main():
    with (BASE / "recovery.csv").open(encoding="utf8") as f:
        print(json.dumps(compare(read(), csv.DictReader(f)), indent=2))


if __name__ == "__main__":
    main()
