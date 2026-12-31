"""Replay logged decisions offline, even if the SMT solver picks a new witness.

No network, GPU, weights or inference server are needed for audit. Every
recorded counterexample must falsify its candidate in the concrete simulator.
"""

from __future__ import annotations

import argparse
import gzip
import json
from itertools import product
from pathlib import Path

from .agents import ARMS, MODELS, trial
from .selection import CHOOSERS, episode
from .systems import CONDITIONS, POSITIVE, SYSTEMS
from .verifier import Verdict, check

ROOT = Path("results/models")


def require(cond, message):
    if not cond:
        raise ValueError(message)


def read(name):
    with gzip.open(ROOT / (name + ".jsonl.gz"), "rt", encoding="utf8") as src:
        yield from map(json.loads, src)


def validate_record(item, selection):
    s = SYSTEMS[item["system"]]
    model, seed, condition = item["model"], item["seed"], item["condition"]
    arms = CHOOSERS if selection else ARMS
    calls = [
        row
        for i, arm in enumerate(arms)
        for j, row in enumerate(item["arms"][arm])
        if "response" in row and (selection or not i or j > 0)
    ]
    queries = [r for arm in arms for r in item["arms"][arm] if "law" in r]
    n_calls, n_queries = len(calls), len(queries)

    def recorded(body):
        row = calls.pop(0)
        require(
            body["prompt"] == row["prompt"] and body["options"]["seed"] == row["seed"],
            "prompt or seed mismatch",
        )
        return {
            key: row[key]
            for key in (
                "response",
                "eval_count",
                "prompt_eval_count",
                "done_reason",
                "eval_duration",
                "total_duration",
            )
            if key in row
        }

    def audit(system, law):
        row = queries.pop(0)
        require(list(law) == row["law"], "proposal mismatch")
        result = check(system, law)
        require(result.status == row["outcome"], "solver verdict mismatch")
        if result.status != "refuted":
            return result
        obs = system.observation(row["witness"]["point"])
        require(
            obs.record() == row["witness"] and obs.residual(law) != 0,
            "spurious counterexample",
        )
        return Verdict("refuted", obs)

    if selection:
        new = episode(s, condition, seed, recorded, audit)
        new["model"] = MODELS[-1]
    else:
        new = trial(model, s, condition, seed, recorded, audit)
    new["runtime"] = item["runtime"]
    require(
        not calls and not queries and new == item,
        f"replay differs for {model}/{s.name}/{condition}/{seed}",
    )
    return n_calls, n_queries


def check_all(records, selection):
    models = MODELS[-1:] if selection else MODELS
    expected = set(product(models, POSITIVE, CONDITIONS, range(12)))
    runtime = {}
    calls = queries = 0
    for item in records:
        key = (item["model"], item["system"], item["condition"], item["seed"])
        require(key in expected, f"unexpected or duplicate trial {key}")
        expected.remove(key)
        old = runtime.setdefault(item["model"], item["runtime"])
        require(old == item["runtime"], "inconsistent runtime")
        a, b = validate_record(item, selection)
        calls += a
        queries += b
    require(not expected, f"{len(expected)} missing trials")
    return {"calls": calls, "queries": queries, "runtime": runtime}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--pack", action="store_true", help="package local generations after replay"
    )
    p.add_argument("--study", choices=("direct", "selection", "both"), default="both")
    args = p.parse_args()
    for name, folder in [("direct", "generations"), ("selection", "selection")]:
        if args.study not in (name, "both"):
            continue
        if args.pack:
            sources = sorted((Path(".local") / folder).rglob("*.json"))
            records = [json.loads(f.read_text(encoding="utf8")) for f in sources]
        else:
            records = list(read(name))
        summary = check_all(records, name == "selection")
        print(name, len(records), summary, flush=True)
        if args.pack:
            ROOT.mkdir(exist_ok=True, parents=True)
            with gzip.GzipFile(
                filename=str(ROOT / (name + ".jsonl.gz")), mode="wb", mtime=0
            ) as log:
                for item in records:
                    log.write((json.dumps(item, separators=(",", ":")) + "\n").encode())


if __name__ == "__main__":
    main()
