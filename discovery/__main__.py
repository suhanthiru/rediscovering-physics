"""Run one exact discovery episode, optionally emitting every counterexample."""

import argparse
import json

from .linear import render
from .search import discover
from .systems import CONDITIONS, SYSTEMS, initial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("system", choices=SYSTEMS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--condition", choices=CONDITIONS, default="restricted")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    s = SYSTEMS[args.system]
    data = initial(s, args.condition, args.seed)
    laws, trace = discover(s, data)
    if args.json:
        print(
            json.dumps(
                {
                    "system": s.name,
                    "features": s.features,
                    "observations": [o.record() for o in data],
                    "basis": laws,
                    "trace": trace,
                },
                indent=2,
            )
        )
        return
    print(f"{s.name} / {args.condition} / {len(data)} observations")
    for step in trace:
        print(
            f"  rank {step['rank']:2d}  {step['status']:8s}  {render(s, step['law'])}"
        )
        if "witness" in step:
            print(
                f"           input {', '.join(step['witness']['point'])}   change {step['residual']}"
            )
    print(f"Dimension {len(laws)} in the {s.width}-term dictionary")
    for c in laws:
        print("  conserved:", render(s, c))


if __name__ == "__main__":
    main()
