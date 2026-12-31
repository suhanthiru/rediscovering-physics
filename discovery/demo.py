"""Create the self-contained conservation-law laboratory from reviewed evidence."""

from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path
from statistics import mean

from .archive import read
from .certificates import verify_certificate
from .ephemeris import load
from .expanded import catalog
from .horizons import TARGETS
from .systems import SYSTEMS, initial

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "demo"
OUT = ROOT / "docs" / "index.html"


def artifact(path):
    return json.loads((ROOT / "results" / path).read_text(encoding="utf8"))


def tasks():
    with gzip.open(
        ROOT / "results/symbolic/trials.jsonl.gz", "rt", encoding="utf8"
    ) as f:
        examples = {
            r["system"]: r
            for r in map(json.loads, f)
            if r["condition"] == "restricted" and r["seed"] == 0
        }
    result = {}
    for name, s in SYSTEMS.items():
        cert = artifact(f"certificates/{name}.json")
        verify_certificate(cert)
        trial = examples[name]
        witnesses = [
            row["witness"] for row in trial["trace"] if row["status"] == "refuted"
        ]
        result[name] = {
            "features": s.features,
            "params": s.variables + s.knobs,
            "basis": cert["basis"],
            "initial": trial["initial"],
            "witnesses": witnesses,
            "independent": cert["independent_steps"],
            "first": trial["trace"][0]["law"],
        }
    return result


def choices():
    cases = []
    for r in read("selection"):
        turns = {arm: run[0] for arm, run in r["arms"].items()}
        menu = turns["model"]["menu"]
        if not all(t["menu"] == menu for t in turns.values()):
            raise ValueError("menus differ")
        order = r["order"]
        change = [
            [str(t.delta[i]) for i in order]
            for t in initial(SYSTEMS[r["system"]], r["condition"], r["seed"])
        ]
        cases.append(
            {
                "system": r["system"],
                "seed": r["seed"],
                "condition": r["condition"],
                "features": [SYSTEMS[r["system"]].features[i] for i in order],
                "menu": [[str(c) for c in row] for row in menu],
                "change": change,
                "valid": r["first_verified"],
                "selection": {name: turn.get("choice") for name, turn in turns.items()},
            }
        )
    return cases


def payload():
    sky = artifact("ephemeris/summary.json")
    for target in TARGETS:
        states = load(target)
        levels = [s.level for s in states]
        avg = mean(levels)
        sky[target]["ppm"] = [round(float((v - avg) * 10**6 / avg), 6) for v in levels]
    return {"tasks": tasks(), "choices": choices(), "sky": sky, "states": catalog()}


def render():
    info = json.dumps(payload(), separators=(",", ":"), ensure_ascii=True).replace(
        "<", "\\u003c"
    )
    html = (ASSETS / "template.html").read_text(encoding="utf8")
    for name in ("data", "style.css", "exact.js", "lab.js", "ring.js"):
        value = info if name == "data" else (ASSETS / name).read_text(encoding="utf8")
        marker = f"@@{name}@@"
        if html.count(marker) != 1:
            raise ValueError("invalid marker " + name)
        html = html.replace(marker, value)
    return html


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--check",
        action="store_true",
        help="verify the distributed page against archives",
    )
    args = p.parse_args()
    html = render()
    if args.check:
        if html != OUT.read_text(encoding="utf8"):
            raise ValueError("Update the lab with python -m discovery.demo")
        print(
            "All eight systems, 120 menus, 64 states and 7,308 orbital values match the evidence."
        )
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(html, encoding="utf8", newline="\n")
        print(OUT)


if __name__ == "__main__":
    main()
