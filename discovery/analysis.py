"""Recompute model outcomes and paired uncertainty from archived responses."""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from itertools import combinations

import numpy as np

from .agents import ARMS, MODELS
from .archive import ROOT, read, require
from .selection import CHOOSERS
from .systems import POSITIVE


def success(steps):
    return int(steps[-1]["outcome"] == "verified")


def sign_test(wins, losses):
    """Exact two-sided McNemar test, conditional on discordant pairs."""
    n = wins + losses
    return min(
        1.0, 2 * sum(math.comb(n, k) for k in range(min(wins, losses) + 1)) / 2**n
    )


def paired(group, a, b):
    deltas = [success(x["arms"][a]) - success(x["arms"][b]) for x in group]
    blocks = [
        [d for d, x in zip(deltas, group, strict=True) if x["seed"] == k]
        for k in range(12)
    ]
    require(len({len(b) for b in blocks}) == 1, "unbalanced bootstrap")
    by_seed = np.mean(blocks, axis=1)
    rng = np.random.default_rng(78349)
    estimates = by_seed[rng.integers(0, 12, size=(20000, 12))].mean(axis=1)
    # Sensitivity only. Resample paired prompts separately within each
    # system × regime, keeping any repeated models within a cell together.
    cells = {}
    for item, delta in zip(group, deltas, strict=True):
        key = (item["system"], item["condition"])
        cells.setdefault(key, [[] for _ in range(12)])[item["seed"]].append(delta)
    stratified = np.zeros(20000)
    for cell in cells.values():
        means = np.mean(cell, axis=1)
        stratified += means[rng.integers(0, 12, size=(20000, 12))].mean(axis=1) / len(
            cells
        )
    wins, losses = deltas.count(1), deltas.count(-1)
    return {
        "contrast": f"{a} - {b}",
        "n": len(group),
        "wins": wins,
        "losses": losses,
        "diff_pp": 100 * sum(deltas) / len(group),
        "p_exact": sign_test(wins, losses),
        "ci95_pp": np.percentile(100 * estimates, [2.5, 97.5]).tolist(),
        "degenerate": bool(np.ptp(by_seed) == 0),
        "sensitivity_stratified_pp": np.percentile(
            100 * stratified, [2.5, 97.5]
        ).tolist(),
    }


def summarize(group, arm):
    runs = [x["arms"][arm] for x in group]
    steps = [step for run in runs for step in run]
    tally = Counter(k["outcome"] for k in steps)
    return {
        "n": len(group),
        "solved": sum(map(success, runs)),
        "queries": len(steps),
        "outcomes": dict(tally),
        "forced_wins": sum(bool(r[-1].get("forced")) and success(r) for r in runs),
        "solved_by_turn": [
            sum(success(r) and len(r) <= t for r in runs) for t in range(1, 5)
        ],
        "by_task": {
            s: sum(success(x["arms"][arm]) for x in group if x["system"] == s)
            for s in POSITIVE
        },
        "by_condition": {
            q: sum(success(x["arms"][arm]) for x in group if x["condition"] == q)
            for q in ("broad", "restricted")
        },
    }


def analyze():
    direct = list(read("direct"))
    selection = list(read("selection"))
    require(len(direct) == 240 and len(selection) == 120, "unexpected corpus size")
    output = {}
    rows = []
    for name, group in [
        *[(m, [x for x in direct if x["model"] == m]) for m in MODELS],
        ("both", direct),
        ("selection", selection),
    ]:
        followup = name == "selection"
        arms = CHOOSERS if followup else ARMS
        contrasts = (
            list(combinations(CHOOSERS, 2))
            if followup
            else [
                ("counterexample", "fixed"),
                ("counterexample", "passive"),
                ("passive", "fixed"),
            ]
        )
        result = {
            "arms": {a: summarize(group, a) for a in arms},
            "contrasts": [paired(group, a, b) for a, b in contrasts],
        }
        if followup:
            eligible = [x for x in group if x["first_verified"]]
            result["first_menu"] = {
                "contains_law": len(eligible),
                "solved_at_1": {
                    a: sum(t["arms"][a][0]["outcome"] == "verified" for t in eligible)
                    for a in arms
                },
                "solved_by_4": {
                    a: sum(success(t["arms"][a]) for t in eligible) for a in arms
                },
            }
        calls = [
            step
            for x in group
            for j, a in enumerate(arms)
            for i, step in enumerate(x["arms"][a])
            if "response" in step and (followup or not j or i)
        ]
        result["actual_calls"] = len(calls)
        result["generation_s"] = sum(t.get("eval_duration", 0) for t in calls) / 1e9
        if not followup:
            result["actual_call_outcomes"] = dict(
                Counter(step["outcome"] for step in calls)
            )
            result["fit_seen"] = sum(bool(step.get("fit")) for step in calls)
        output[name] = result
        if name == "both":
            continue
        for item in group:
            for a in arms:
                turns = item["arms"][a]
                rows.append(
                    {
                        "study": "selection" if followup else "direct",
                        **{
                            k: item[k] for k in ("system", "model", "seed", "condition")
                        },
                        "arm": a,
                        "success": success(turns),
                        "turns": len(turns),
                        "forced": int(turns[-1].get("forced", False)),
                        "first_menu_has_law": int(bool(item["first_verified"]))
                        if followup
                        else "",
                        "outcomes": " ".join(t["outcome"] for t in turns),
                    }
                )
    return output, rows


def main():
    output, rows = analyze()
    with (ROOT / "summary.json").open("w", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(output, indent=2) + "\n")
    with (ROOT / "trials.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for name, r in output.items():
        print(
            name,
            r["actual_calls"],
            r.get("fit_seen"),
            r.get("actual_call_outcomes", {}),
        )
        print(
            [f"{a}: {stats['solved']}/{stats['n']}" for a, stats in r["arms"].items()]
        )
        print(r.get("first_menu", {}))
        print(r["contrasts"][0 if name != "selection" else 1])


if __name__ == "__main__":
    main()
