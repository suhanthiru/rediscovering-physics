# A proof meets an ephemeris

[Plan](../../TRANSFER.md) · [Queries and provenance](source.json) ·
[Earth](earth.csv.gz) · [Earth-Moon barycenter](emb.csv.gz) ·
[Exact witness pairs](summary.json) · [Lean proofs](../../Physics/Ephemeris.lean)

The analytic model preserves **L = x vy − y vx**, the ecliptic-normal
component of specific angular momentum. Does one constant level fit a more
complex trajectory? Compare two definitions of the moving body with a
fixed Sun origin. Both series reject exact constancy. The measured
variation differs substantially.

| Target | Dates | Epochs | Range / mean (ppm) | RMS daily change / mean (ppm) |
|---|---|---:|---:|---:|
| Earth center | Full | 3,654 | 978.75 | 67.933 |
| | Through 2019 | 1,826 | 965.77 | 67.891 |
| | From 2020 | 1,828 | 971.17 | 67.971 |
| Earth-Moon barycenter | Full | 3,654 | 24.31 | 0.142 |
| | Through 2019 | 1,826 | 18.14 | 0.115 |
| | From 2020 | 1,828 | 23.86 | 0.164 |

Each range uses the maximum minus the minimum, with the mean over that
period. Daily differences use adjacent samples within the period. These
are deterministic descriptions of two dependent series.

## What is certified?

Give x,y an independent radius ε au and vx,vy a radius ε au/day. The two
products use disjoint coordinates. Each product's extrema occur at the
four corners of its rectangle. Subtract their intervals to obtain the
exact attainable range [lᵢ, uᵢ] for each epoch. Continuity supplies all
intermediate levels. The intersection is empty iff A = max lᵢ exceeds
B = min uᵢ. Those two extrema give a witness containing only two dates.

The smallest achievable worst absolute distance to a common level is
max(0, (A−B)/2). The two extremal intervals force that bound, and their
midpoint attains it by clamping to each interval. This minimization lets
each epoch vary independently. It imposes no equations between dates.

| Target | ε | Highest lower bound | Lowest upper bound | Minimum worst distance / mean (ppm) |
|---|---:|---|---|---:|
| Earth | 1e−12 | 2017-05-26 | 2022-07-14 | 489.38 |
| Earth | 1e−7 | 2017-05-26 | 2022-07-14 | 481.50 |
| Barycenter | 1e−12 | 2023-11-02 | 2019-09-11 | 12.15 |
| Barycenter | 1e−7 | 2024-12-21 | 2019-09-23 | 5.19 |

All 12 two-date tests (two targets × three periods × two tolerances)
also return UNSAT when Z3 gets the original eight real variables, box
constraints and one equality. For the four full-period witnesses, Lean
checks the separation using [a general corner bound](../../Physics/Box.lean)
and exact **rational** coordinates. The proof concerns the selected pair.
Finding the extremal dates in the entire archive is a separate Python
calculation. The [tests](../../tests/test_ephemeris.py) match each
statement to the data and include a compatible kick-drift trajectory.

## Reproduce offline

```sh
python -m discovery.ephemeris
python -m discovery.witness
lake build
python -m pytest -q tests/test_ephemeris.py
```

The files contain numeric output of [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/horizons/),
DE441, compressed without changing the printed vector digits. Dates are
ISO midnight TDB, 2015-01-01 through 2025-01-01 inclusive. Frame is
ecliptic J2000, geometric vectors in au and au/day, center 500@10. Both
targets share the same epochs. The [manual](https://ssd.jpl.nasa.gov/horizons/manual.html)
describes IDs 399 and 3 and the effects of target choice.

The analysis needs no web service. For a fresh source export only, run
`python -m discovery.horizons --download`. It serializes the two requests,
caches replies and checks the schema. See the [API reference](https://ssd-api.jpl.nasa.gov/doc/horizons.html)
and [fair use policy](https://ssd-api.jpl.nasa.gov/doc/index.php).
The archived API signature is 1.2. The documentation lists 1.3, adding
mention of TIME_TYPE. We check the returned TDB headers and Julian days.

These boxes are stress tests chosen for this study. They are unrelated to
uncertainty estimates for DE441. Orbital ephemerides are numerical
estimates. External forces, reference motion and model details matter.
The experiment alone cannot assign a cause to deviations or assess
conservation in an isolated physical system.
