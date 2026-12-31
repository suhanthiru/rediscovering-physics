# Extension plan · taking a theorem outside its simulator

This exploratory check comes after the main benchmark, language-model runs
and excavation transfer. It uses an independent numerical source. The plan
is recorded before downloading orbital state vectors.

## Question

Our central kick followed by drift preserves the z component of specific
angular momentum, L = x vy − y vx. This identity also holds after projecting
a three-dimensional central kick and drift onto the xy plane. What evidence
would it take to **reject** exact constancy on a different trajectory when
the reported coordinates can vary inside small boxes?

Use [NASA/JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html)
geometric vectors relative to the Sun (center 500@10), ecliptic J2000,
astronomical units and days, daily at midnight TDB from 2015-01-01 through
2025-01-01 inclusive. Compare Earth center (399) and Earth-Moon barycenter
(3) on identical dates. The second choice reduces short-period motion of
Earth around the system barycenter. Neither trajectory is an isolated
two-body experiment. Ephemerides are numerical estimates, not raw
measurements or a test of fundamental physics.

## Fixed checks

1. Report peak-to-peak variation relative to the mean and RMS daily change
   relative to that mean in parts per million. Split the time series at
   2020-01-01 TDB. Give the full, earlier and later results. No parameter
   fitting or time-series independence assumption.
2. Use exact decimal-to-rational conversion. At each epoch allow each
   in-plane position coordinate to move independently by 10⁻¹² au and each
   velocity coordinate by 10⁻¹² au/day. Repeat with 10⁻⁷ in the corresponding
   units as a sensitivity check. These are chosen tolerances, not JPL error
   estimates. Calculate the exact attainable interval for L and intersect
   across epochs. If empty, retain a two-date witness and check infeasibility
   independently with a solver. Measure the smallest worst-case distance
   to a shared level.
3. Check the procedure on an exact positive control. State explicitly what
   this projection test cannot establish about orbits or sources of error.

A failed consistency test rejects only this fixed scalar identity on these
reported numbers within these boxes. It does not refute the proved
conditional theorem. A pass would not demonstrate dynamical feasibility.
