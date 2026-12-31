"""Exploratory diagnostic. Does an LLM add value as a hypothesis chooser?"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from random import Random

from .agents import BUDGET, MODELS, message, order_for
from .collect import api, generate
from .linear import Fit, primitive
from .systems import CONDITIONS, POSITIVE, SYSTEMS, initial
from .verifier import check

CHOOSERS = ("model", "random", "simple")


def menu_for(data, order, rng):
    fit = Fit(len(order))
    for o in data:
        fit.add([o.delta[i] for i in order])
    menu = [list(c) for c in fit.basis()]
    rng.shuffle(menu)
    return menu


def options(data, order, menu, seed, t):
    context = message(data, order).split("All coefficients")[0].strip()
    # Replace the raw coefficient prompt with a choice prompt.
    rows = message(data, order).split("\n")[1:]
    choices = [str(i) + ": " + str(v) for i, v in enumerate(menu)]
    return {
        "model": MODELS[-1],
        "stream": False,
        "keep_alive": "5m",
        "prompt": context + " A linear algebra tool found the following candidates. "
        "All fit the given changes. Which one is most likely to be a general law? "
        f"Return JSON with key choice and one index from 0 to {len(menu) - 1}."
        + "\nChanges\n"
        + "\n".join(rows)
        + "\nCandidates\n"
        + "\n".join(choices),
        "format": {
            "type": "object",
            "properties": {
                "choice": {"type": "integer", "enum": list(range(len(menu)))}
            },
            "required": ["choice"],
            "additionalProperties": False,
        },
        "options": {
            "seed": 1091 + 101 * seed + t,
            "num_ctx": 2048,
            "num_predict": 64,
            "temperature": 0.7,
            "top_p": 0.9,
        },
    }


def restore(row, order):
    original = [0] * len(order)
    for j, c in zip(order, row, strict=True):
        original[j] = c
    return primitive(original)


def run(s, condition, seed, chooser, propose, oracle=check):
    data = initial(s, condition, seed)
    order = order_for(s, condition, seed)
    rng = Random(f"choose/{s.name}/{condition}/{seed}")
    turns = []
    for t in range(BUDGET):
        mrng = Random(f"menu/{s.name}/{condition}/{seed}/{t}")
        menu = menu_for(data, order, mrng)
        if not menu:
            raise AssertionError("empty menu in a positive system")
        row = {"menu": menu, "forced": len(menu) == 1}
        turns.append(row)
        if len(menu) == 1:
            choice = 0
        elif chooser == "simple":
            choice = min(
                range(len(menu)),
                key=lambda i: (sum(v != 0 for v in menu[i]), sum(map(abs, menu[i]))),
            )
        elif chooser == "random":
            choice = rng.randrange(len(menu))
        elif chooser == "model":
            body = options(data, order, menu, seed, t)
            reply = propose(body)
            row.update(prompt=body["prompt"], seed=body["options"]["seed"], **reply)
            try:
                obj = json.loads(reply["response"])
                choice = obj["choice"]
                if (
                    set(obj) != {"choice"}
                    or type(choice) is not int
                    or not 0 <= choice < len(menu)
                ):
                    raise ValueError
            except (TypeError, ValueError, KeyError):
                row.update(outcome="invalid")
                continue
        else:
            raise ValueError(chooser)
        law = restore(menu[choice], order)
        if any(o.residual(law) for o in data):
            raise AssertionError("menu candidate failed a visible observation")
        result = oracle(s, law)
        row.update(choice=choice, law=list(law), outcome=result.status)
        if result.status == "verified":
            break
        if result.status == "unknown":
            raise RuntimeError(result.reason)
        row.update(witness=result.witness.record())
        data.append(result.witness)
    return turns


def episode(s, condition, seed, propose, oracle=check):
    arms = {
        chooser: run(s, condition, seed, chooser, propose, oracle)
        for chooser in CHOOSERS
    }
    order = order_for(s, condition, seed)
    first = arms["simple"][0]["menu"]
    return {
        "system": s.name,
        "condition": condition,
        "seed": seed,
        "order": order,
        "first_verified": [
            i
            for i, c in enumerate(first)
            if check(s, restore(c, order)).status == "verified"
        ],
        "arms": arms,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(".local/selection"))
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    info = next(m for m in api("tags")["models"] if m["name"] == MODELS[-1])
    meta = {
        "ollama": api("version")["version"],
        "digest": info["digest"],
        "quantization": info["details"]["quantization_level"],
    }
    for name in POSITIVE:
        for condition in CONDITIONS:
            for seed in range(12):
                path = args.out / f"{name}-{condition}-{seed:02d}.json"
                if path.exists():
                    if json.loads(path.read_text(encoding="utf8"))["runtime"] != meta:
                        raise ValueError(f"runtime changed at {path}")
                    continue
                rec = episode(SYSTEMS[name], condition, seed, generate)
                rec.update(model=MODELS[-1], runtime=meta)
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(rec) + "\n", encoding="utf8")
                tmp.replace(path)
                print(path.name, [len(t) for t in rec["arms"].values()], flush=True)


if __name__ == "__main__":
    main()
