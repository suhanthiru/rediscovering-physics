"""Collect a resumable, local-only model comparison against an existing Ollama."""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

from .agents import MODELS, trial
from .systems import CONDITIONS, POSITIVE, SYSTEMS


def api(route, data=None):
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/" + route,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=180) as res:
        return json.load(res)


def generate(body):
    for attempt in range(3):
        try:
            result = api("generate", body)
            if not result.get("done") or "response" not in result:
                raise RuntimeError("incomplete generation")
            return {
                k: result[k]
                for k in (
                    "response",
                    "eval_count",
                    "prompt_eval_count",
                    "done_reason",
                    "eval_duration",
                    "total_duration",
                )
                if k in result
            }
        except (urllib.error.URLError, TimeoutError, RuntimeError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(".local/generations"))
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--seeds", type=int, choices=range(1, 13), default=12)
    args = parser.parse_args()
    installed = {m["name"]: m for m in api("tags")["models"]}
    server = api("version")["version"]
    for model in [args.model] if args.model else MODELS:
        if model not in installed:
            raise SystemExit(f"Missing local {model}. No model was downloaded.")
        info = installed[model]
        metadata = {
            "digest": info["digest"],
            "ollama": server,
            "quantization": info["details"]["quantization_level"],
        }
        folder = args.out / model.replace(":", "_")
        folder.mkdir(exist_ok=True, parents=True)
        for s in POSITIVE:
            for condition in CONDITIONS:
                for seed in range(args.seeds):
                    dest = folder / f"{s}-{condition}-{seed:02d}.json"
                    if dest.exists():
                        old = json.loads(dest.read_text(encoding="utf8"))
                        if old["runtime"] != metadata:
                            raise ValueError(f"runtime changed at {dest}")
                        continue
                    record = trial(model, SYSTEMS[s], condition, seed, generate)
                    record["runtime"] = metadata
                    tmp = dest.with_suffix(".tmp")
                    tmp.write_text(
                        json.dumps(record, ensure_ascii=False) + "\n", encoding="utf8"
                    )
                    tmp.replace(dest)
                    print(
                        model,
                        dest.name,
                        " ".join(
                            f"{k}={v[-1]['outcome']}({len(v)})"
                            for k, v in record["arms"].items()
                        ),
                        flush=True,
                    )


if __name__ == "__main__":
    main()
