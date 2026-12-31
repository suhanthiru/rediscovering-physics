# Numerical transfer to a heightmap simulator

[All 2,400 observations](steps.csv) · [Derived metrics](summary.json)

The exact ledger assumes an expansion factor and transfers between three
coordinates. Does the same law hold when the input comes from a 128 × 128
grid with a finite bucket, relaxation, deposition and sloping surfaces?

Use the original [terrain-world-model simulator](https://github.com/suhanthiru/terrain-world-model/tree/c6c217fd9cb3b64cf26229b4b52e7393e95704c5/src/terrain).
The measurement code differences the two heightmaps directly, multiplies by
cell area and uses cut and placed volumes from the two operation records.
It never reads the simulator's residual. The absolute height datum cancels,
so a negative grid height is valid. No neural predictions enter this test.

## Replication

```sh
# From the study root. Only needed to resimulate the data.
python -m pip install scipy==1.15.3
git clone https://github.com/suhanthiru/terrain-world-model.git ../terrain-world-model
git -C ../terrain-world-model checkout --detach c6c217fd9cb3b64cf26229b4b52e7393e95704c5
python -m discovery.terrain --source ../terrain-world-model

# Recompute every summary number from the archived CSV.
python -m discovery.terrain
```

Cross four terrain families, five expansion factors, and six paired seed
settings. Each of the 120 episodes contains 20 steps. Two angles alternate
by seed. The final three seeds use the uniform action sampler. Paired
settings share actions across factors. Cycles within a rollout are dependent.

Fit on 720 flat/trench steps with expansion 1.15, 1.25 and 1.35. Evaluate on
480 slope/pile steps with expansion 1.20 and 1.30. The other 1,200 combinations
contribute only to the complete-grid check. Compute the smallest right singular
vector of the three columns (change, cut, deposit) and normalize the first
coefficient to one. The numerical rank threshold is an absolute 1e-9.
At a single expansion factor the matrix has rank one and two independent
relations fit. Changing expansion raises the rank to two. The inferred
coefficients agree with (1, 1, −1) to numerical precision.

| Balance rule on held-out steps | Mean absolute residual |
|---|---:|
| Assume constant terrain volume | 22.18 L |
| Freeze expansion at 1.25 | 4.44 L |
| Recovered ledger on double-precision heights | < 1e-9 L |
| Same ledger after rounding heights to 0.2 mm | 3.57 mL |
| Same ledger after rounding heights to 1 mm | 22.74 mL |

The rounding experiments change only height observations. Cut and deposit
remain high precision. Recovery of one scalar ledger law says nothing about
where the material moved, whether the geometry is plausible, or agreement
with field measurements. The simulator itself implements a balance rule.
This experiment checks consistency across representations.
