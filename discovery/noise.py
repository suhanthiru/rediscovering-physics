"""Sensitivity diagnostic with known invariant dimension and synthetic noise."""

import csv
from pathlib import Path
from random import Random

import numpy as np

from .certificates import certify
from .systems import SYSTEMS, sample

LEVELS = (0.0, 0.0001, 0.001, 0.01, 0.1)


def curves(system, seed, basis):
    rng = Random(f"noise/{system.name}/{seed}")
    x = np.asarray([sample(system, rng).delta for _ in range(64)], dtype=float)
    scale = np.sqrt(np.mean(x * x, axis=0))
    if (scale == 0).any():
        raise ValueError("unexcited measurement coordinate")
    z = x / scale
    k = len(basis)
    if k:
        # For z = x / scale a null vector c becomes scale * c.
        target = np.linalg.qr((scale * np.asarray(basis, dtype=float)).T)[0]
        projection = target @ target.T
    error = np.random.default_rng(
        801 * seed + list(SYSTEMS).index(system.name)
    ).standard_normal(z.shape)
    for sigma in LEVELS:
        trial = z + sigma * error
        _, singular, v = np.linalg.svd(trial, full_matrices=False)
        angle = None
        if k:
            learned = v[-k:].T
            sin_max = np.linalg.norm(learned @ learned.T - projection, ord=2)
            angle = float(np.degrees(np.arcsin(min(1.0, sin_max))))
        yield {
            "name": system.name,
            "seed": seed,
            "sigma": sigma,
            "true_dim": k,
            "max_angle_deg": angle,
            "numerical_nullity": system.width - int(np.linalg.matrix_rank(trial)),
            "min_over_max": float(singular[-1] / singular[0]),
        }


def main():
    path = Path("results/symbolic/noise.csv")
    path.parent.mkdir(exist_ok=True, parents=True)
    rows = []
    for s in SYSTEMS.values():
        basis = certify(s)["basis"]
        for seed in range(32):
            rows.extend(curves(s, seed, basis))
    with path.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for level in LEVELS:
        group = [r for r in rows if r["true_dim"] and r["sigma"] == level]
        print(
            level,
            "median, 95th percentile (degrees)",
            np.percentile([r["max_angle_deg"] for r in group], [50, 95]),
            "nullity retained",
            sum(r["numerical_nullity"] == r["true_dim"] for r in group),
        )


if __name__ == "__main__":
    main()
