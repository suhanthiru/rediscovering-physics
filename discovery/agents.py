"""Paired experiments. Only the returned request is sent to the local model."""

from __future__ import annotations

import json
from random import Random

from .linear import primitive
from .systems import initial, sample
from .verifier import check

MODELS = ("qwen2.5:3b-instruct", "qwen2.5:7b-instruct")
ARMS = ("fixed", "passive", "counterexample")
BUDGET = 4


def order_for(s, condition, seed):
    order = list(range(s.width))
    Random(f"order/{s.name}/{condition}/{seed}").shuffle(order)
    return order


def message(data, order):
    """Names, units, task descriptions, old guesses and target vectors are hidden."""
    rows = ["[" + ", ".join(str(o.delta[i]) for i in order) + "]" for o in data]
    return (
        f"Each row gives exact changes of {len(order)} measured quantities during one transition. "
        "Find a conserved quantity. Return a nonzero integer coefficient vector c such that "
        "the dot product of every row with c is zero. Fractions are exact. "
        "The same law should hold on unseen transitions. Prefer a small number of nonzero entries. "
        "All coefficients must be between -3 and 3. Return JSON with key c only, "
        f"containing exactly {len(order)} integers in the column order below.\n"
        + "\n".join(rows)
    )


def request(model, data, order, seed, turn):
    d = len(order)
    return {
        "model": model,
        "stream": False,
        "keep_alive": "5m",
        "options": {
            "num_ctx": 2048,
            "temperature": 0.7,
            "top_p": 0.9,
            "seed": 1091 + 101 * seed + turn,
            "num_predict": 128,
        },
        "prompt": message(data, order),
        "format": {
            "type": "object",
            "properties": {
                "c": {
                    "type": "array",
                    "items": {"type": "integer", "minimum": -3, "maximum": 3},
                    "minItems": d,
                    "maxItems": d,
                }
            },
            "required": ["c"],
            "additionalProperties": False,
        },
    }


def parse(text, order):
    x = json.loads(text)
    if type(x) is not dict or x.keys() != {"c"}:
        raise ValueError("expected a single c field")
    row = x["c"]
    if type(row) is not list or len(row) != len(order):
        raise ValueError("invalid width")
    if not all(type(v) is int and abs(v) <= 3 for v in row):
        raise ValueError("expected integers in [-3,3]")
    restore = [0] * len(row)
    for i, v in zip(order, row, strict=True):
        restore[i] = v
    return primitive(restore)


def evaluate(s, answer, order, data, oracle=check):
    try:
        law = parse(answer, order)
    except ValueError as error:
        return {"outcome": "invalid", "reason": str(error)}, None
    result = oracle(s, law)
    record = {
        "outcome": result.status,
        "law": list(law),
        "fit": all(o.residual(law) == 0 for o in data),
    }
    if result.reason:
        record["reason"] = result.reason
    if result.witness:
        record["witness"] = result.witness.record()
    return record, result.witness


def trial(model, s, condition, seed, generate, oracle=check):
    """A single paired trial. No arm-specific examples in the first turn."""
    data = initial(s, condition, seed)
    order = order_for(s, condition, seed)
    rng = Random(f"extra/{s.name}/{condition}/{seed}")
    extra = [sample(s, rng) for _ in range(BUDGET - 1)]
    common = None
    arms = {}
    for arm in ARMS:
        seen = data.copy()
        turns = []
        for turn in range(BUDGET):
            body = request(model, seen, order, seed, turn)
            if turn == 0 and common is not None:
                reply = common
            else:
                reply = generate(body)
                if turn == 0:
                    common = reply
            judgment, witness = evaluate(s, reply["response"], order, seen, oracle)
            item = {
                "prompt": body["prompt"],
                "seed": body["options"]["seed"],
                **reply,
                **judgment,
            }
            turns.append(item)
            if judgment["outcome"] == "verified" or turn == BUDGET - 1:
                break
            if arm != "fixed":
                chosen = witness if arm == "counterexample" and witness else extra[turn]
                item["addition"] = chosen.record()
                seen.append(chosen)
        arms[arm] = turns
    return {
        "model": model,
        "system": s.name,
        "condition": condition,
        "seed": seed,
        "order": order,
        "initial": [o.record() for o in data],
        "arms": arms,
    }
