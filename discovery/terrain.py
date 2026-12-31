"""Measure the ledger against the pinned 128 × 128 excavation simulator.

Use actual height changes and the independently reported cut/deposit
volumes. Never use the simulator's stored residual as an input.
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

PIN = "c6c217fd9cb3b64cf26229b4b52e7393e95704c5"
FAMILIES = ("flat", "trench", "slope", "pile")
SWELLS = (1.15, 1.20, 1.25, 1.30, 1.35)


def run(source):
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(source), *args], text=True
        ).strip()

    if git("rev-parse", "HEAD") != PIN or git(
        "status", "--porcelain", "--", "src/terrain"
    ):
        raise ValueError("use a clean terrain-world-model checkout at " + PIN)
    sys.path.insert(0, str(source / "src"))
    from terrain import ExcavationSim, SoilParams, sample

    for family_id, family in enumerate(FAMILIES):
        for r in SWELLS:
            for seed in range(6):
                angle = (30, 40)[seed % 2]
                rng = np.random.default_rng(9104 + family_id * 100 + seed)
                sim = ExcavationSim(
                    family, SoilParams(angle, r), seed=801 + family_id * 100 + seed
                )
                for tick in range(20):
                    a = sim.height.copy()
                    b, stats = sim.step(
                        sample(rng, policy="heuristic" if seed < 3 else "uniform")
                    )
                    if stats.hit_cap or not np.isfinite(b).all():
                        raise RuntimeError(
                            (family, r, seed, tick, "unsettled or nonfinite terrain")
                        )
                    m = sim.grid.cell_area
                    change = float((b - a).sum(dtype=np.float64) * m)

                    def rounded(h, a=a, b=b, m=m):
                        return float((np.rint(b / h) - np.rint(a / h)).sum() * h * m)

                    yield {
                        "family": family,
                        "swell": r,
                        "seed": seed,
                        "tick": tick,
                        "theta": angle,
                        "cut": stats.removed,
                        "deposit": stats.deposited,
                        "change": change,
                        "quantized_02mm": rounded(0.0002),
                        "quantized_1mm": rounded(0.001),
                        "clipped": int(stats.capacity_clipped),
                        "empty": int(stats.empty_cut),
                    }


def analyze(rows):
    def matrix(selection, key):
        return np.array(
            [[float(t[k]) for k in (key, "cut", "deposit")] for t in selection]
        )

    train = [
        t
        for t in rows
        if t["family"] in FAMILIES[:2] and float(t["swell"]) in SWELLS[::2]
    ]
    test = [
        t
        for t in rows
        if t["family"] in FAMILIES[2:] and float(t["swell"]) in SWELLS[1::2]
    ]
    constant = [t for t in train if float(t["swell"]) == 1.25]
    result = {
        "steps": len(rows),
        "train": len(train),
        "test": len(test),
        "constant_rank": int(
            np.linalg.matrix_rank(matrix(constant, "change"), tol=1e-9)
        ),
        "variable_rank": int(np.linalg.matrix_rank(matrix(train, "change"), tol=1e-9)),
    }
    for key in ("change", "quantized_02mm", "quantized_1mm"):
        X = matrix(train, key)
        w = np.linalg.svd(X, full_matrices=False)[2][-1]
        w = w / w[0]
        Y = matrix(test, key)
        signed = Y @ np.array([1.0, 1.0, -1.0])
        defect = abs(signed)
        result[key] = {
            "fit": w.tolist(),
            "test_mean_abs_m3": float(defect.mean()),
            "test_max_abs_m3": float(defect.max()),
            "test_fit_mean_abs_m3": float(abs(Y @ w).mean()),
            "test_fixed_swell_mean_abs_m3": float(abs(Y[:, 0] - 0.25 * Y[:, 1]).mean()),
            "test_naive_mean_abs_m3": float(abs(Y[:, 0]).mean()),
            "test_abs_per_cut": float(defect.sum() / Y[:, 1].sum()),
            "all_max_abs_m3": float(
                abs(matrix(rows, key) @ np.array([1.0, 1.0, -1.0])).max()
            ),
        }
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--source",
        type=Path,
        help="local upstream checkout to regenerate the observations",
    )
    args = p.parse_args()
    out = Path("results/terrain")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "steps.csv"
    if args.source:
        rows = list(run(args.source.resolve()))
        with path.open("w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    with path.open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    report = json.dumps(analyze(rows), indent=2)
    (out / "summary.json").write_text(report + "\n", encoding="utf8")
    print(report)


if __name__ == "__main__":
    main()
