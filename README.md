# Rediscovering Physics

[![Proofs and replay](https://github.com/suhanthiru/rediscovering-physics/actions/workflows/check.yml/badge.svg)](https://github.com/suhanthiru/rediscovering-physics/actions/workflows/check.yml)

**What can a counterexample teach?** Four elastic collisions suggest
kinetic energy is conserved. One well-chosen collision breaks the pattern.
Can an exact learner use that information? Can a language model?

[Read the 11-page study](paper/Rediscovering-Physics.pdf)
 · [Download the offline notebook](https://github.com/suhanthiru/rediscovering-physics/raw/refs/heads/main/docs/index.html)
 · [Inspect proofs](Physics/)
 · [Browse the evidence](results/README.md)

[![A proposed kinetic-energy law fits four collisions. A fifth collision with no rebound changes twice the energy from 2 to 4/3.](docs/experiment.png)](demo/README.md)

Open [docs/index.html](docs/index.html) locally. Change the coefficients,
try a different system, choose from the same candidates as Qwen, compare
two traffic rings or inspect a pair of NASA/JPL dates that cannot share
one angular-momentum level.
The notebook runs offline.

## Findings

| Comparison | Outcome | Interpretation |
|---|---|---|
| [Exact regression](results/symbolic/recovery.csv) | 512/512 full spaces recovered with Z3 feedback, 484/512 with random rows, 25/512 from the initial observations | A refutation of a fitted vector increases the observed rank by exactly one. |
| [Finite-state analysis](results/symbolic/traffic-exact.csv) | All 28 random misses came from traffic. The exact expected count is 30.29. | Counting subspaces compresses 2⁶⁰ broad histories into at most 1,467 final spaces. |
| [Direct model proposals](results/models/README.md) | Counterexamples and fixed inputs each solved 0/120 with Qwen 3B and 4/120 with 7B. | Only 12 of 2,367 calls even fit the displayed rows. |
| [Algebra tool follow-up](FOLLOWUP.md) | 7B solved 109/120, a sparsity rule 113/120, random choice 103/120. | The tool does much of the work. Qwen’s last choice was forced in 48 wins. |
| [Excavation transfer](results/terrain/README.md) | 2,400 simulated digs. Mean error on 480 held-out steps rose to 22.74 mL after rounding heights to 1 mm. | A scalar balance checks volume, without establishing where material moved. |
| [Orbital transfer](results/ephemeris/README.md) | 7,308 vectors from JPL Horizons. Two dates suffice to reject exact constancy at each chosen tolerance. | A theorem for a central kick and drift need not describe a multi-body ephemeris. |
| [Larger dictionaries](results/expanded/README.md) | A cubic law distinguishes two equal-count traffic configurations. No conserved quadratic can separate this pair. | Lean classifies every observable on the six-site ring by particle count and one cubic. |

The endpoints differ. Regression must recover the **entire invariant
space**, including zero-dimensional controls. The model must propose
**one verified law** on a positive system within four turns.
No experiment infers unrestricted laws from field measurements.

## Start with one collision

Use Python 3.12 from a fresh environment in the project root.

```sh
python -m pip install -e ".[test]"
python -m discovery impact --condition restricted --seed 0
python -m discovery orbit --json
python -m pytest -q
```

In the impact example, the incoming velocities are 0 and −1, and the
two masses are 1 and 2. At zero restitution both leave at −2/3.
Twice the kinetic energy falls by 2/3. Momentum stays at −2.
The [worked Lean proof](Physics/Worked.lean) certifies the four
initial rows, the refutation and the entire surviving space. Its five
rows and two proposed laws are checked against the archived trial.
The [concrete simulator](discovery/systems.py) uses the center of
mass, while the [Z3 encoding](discovery/verifier.py) uses impulse.

## How the proof works

An observation is a feature difference Δφ. Fit rational coefficients
c from the homogeneous equations c · Δφ = 0. For each fitted basis
vector, ask whether an allowed step changes the proposed quantity.

- **SAT** gives an input. Replay it concretely and require a nonzero
  residual. The new row cannot be in the old row span.
- **UNSAT** verifies the candidate in the encoded domain. If a whole
  basis verifies, linearity gives every combination. All genuine laws
  are in the fitted space because every included row is admissible.
- **Unknown** stops the exact search. It gives no evidence for a law.

For initial rank r, dictionary width d and true dimension k, exactly
d−r−k refutations suffice. The [general Lean proof](Physics/Progress.lean)
constructs the one-dimensional reduction, removes redundant rows and
proves that no shorter list of legal observations has the same kernel.
This is a count of observations. The
verifier has privileged access to the transition rule, and a solver
query can cost far more than drawing a row.

The [rank certificates](results/certificates/) give independent admissible
steps and universally valid laws whose dimensions sum to d. SymPy
matches polynomial coefficients or checks all 64 configurations.
[Lean 4](Physics/Complete/) proves eight rational classifications.
The [proof audit](Audit.lean) covers 70 theorems and supporting lemmas including exact defects,
rollout composition, flux cancellation, four orbital contradictions
and an [all-functions classification](Physics/Traffic.lean).
For a short explanation of the formal claims and what the checker still
trusts, see the [proof guide](Physics/README.md).

## A law the original search missed

The two states `100100` and `101000` each contain two cars. One repeats
after three ticks and one after six. On this specific ring, the sum of
occupied opposite pairs, consecutive triples and alternating triples
is a conserved cubic. Together with particle count, it distinguishes
all nine recurrent components. With the boundary open every state
empties within eleven steps. See the [argument, proof and exact rank
sweep](results/expanded/README.md). This is a follow-up to the frozen
benchmark, with a separate [analysis plan](DICTIONARIES.md).

## Reproduce without a GPU

```sh
python -m discovery.audit        # reconstruct all 512 trials with SymPy
python -m discovery.archive      # replay 2,568 stored generations and their verdicts
python -m discovery.analysis     # rebuild paired estimates and intervals
python -m discovery.terrain      # rescore the archived heightmap measurements
python -m discovery.ephemeris    # check all orbital intervals and real-valued witnesses
python -m discovery.expanded     # classify 36 larger expression sets and all traffic states
lake build                       # Lean 4.24.0, Std only
lake env lean Audit.lean
```

See [all experiment commands](results/README.md), [notebook tests](demo/README.md)
and [PDF build instructions](paper/README.md). The raw files preserve
misses, malformed responses, shuffles, seeds and witnesses. Model
regeneration requires compatible weights. Auditing uses recorded answers.

## Study record and limitations

The [original design](PROTOCOL.md) and [inference decisions](INFERENCE.md)
precede the direct model runs. [Menu selection](FOLLOWUP.md) was planned
after the 3B result. The [orbital plan](TRANSFER.md) predates the external
data download. The model comparison has just twelve seed blocks, and all
direct successes occur on one system. The tests support no broad claim
about agent performance. Noise can remove the exact null space even when
estimated directions remain useful. See [all noise trials](results/symbolic/noise.csv).

This is an independent, AI-assisted technical study. OpenAI Codex helped
with implementation, proofs, experiments, writing and analysis. The report
discusses prior work on invariant inference and conservation laws. It has
not undergone peer review.
