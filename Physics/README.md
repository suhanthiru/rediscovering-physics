# Reading the proofs

The shortest route from the opening example to the general result runs
through [Worked.lean](Worked.lean) and [Progress.lean](Progress.lean).
Both use Lean 4.24.0 and its standard library.

## How much did the fifth collision tell us?

The six coordinates are the coefficients of `u, v, u², v², u³, v³`.
An observation is the change of those six features in one collision.
It acts on a proposed law by a dot product. A law fits when that product
is zero for every observed row. A global law must also fit every permitted
collision, including the unobserved ones.

| Before velocities | Restitution | Rank after the observation |
|---|---|---|
| 4, 2 | 1 | 1 |
| 6, 3 | 1 | 2 |
| 6, −2 | 1 | 3 |
| 5, 4 | 1 | 4 |
| 0, −1 | 0 | 5 |

The first four rows admit the vector (0, 0, 1, 2, 0, 0), twice kinetic
energy. The fifth row is (−2/3, 1/3, 4/9, −5/9, −8/27, 19/27).
Its dot product with that vector is −2/3. The new kernel consists
precisely of multiples of (1, 2, 0, 0, 0, 0), the momentum coefficients.

In [Worked.lean](Worked.lean), `restricted` exhibits a fitted vector with a
nonzero residual for each of the first four observations. The vectors
prove independence. They need not be proposals from the search.
`energy_fits`, `residual` and `counterexample` exhibit the fifth step.
`fitted` proves both inclusions for the final spanning list, while
`momentum_law` covers every allowed rational collision. Finally,
`one_is_optimal` connects the trial to the general bound.

## Why can no shorter list identify the same space?

Fix a dictionary of d features. Write V for the current space of fitting
coefficients, t for the next linear observation, and p for a candidate
that fits V's constraints but fails t. The map

```text
P(x) = x − (t(x) / t(p)) p
```

is linear, kills p and fixes every vector in the new kernel.

1. **Upper bound.** At least one generator of V fails t. Choose it as p.
   Project the other generators. They span the new kernel, so a minimum
   spanning list becomes at least one element shorter.
2. **Lower bound.** Every x in V is the sum of P(x) and a multiple of p.
   Any spanning list for the kernel, extended by p, must span V. The
   dimension can therefore fall by at most one.
3. **Equality.** In [Progress.lean](Progress.lean) the two constructions
   are `shorter` and `extend`. The lemma `drop_one` combines them.
   `compress` removes redundant observations from any sequence. A
   progress-only sequence between fixed endpoints has a unique length.
4. **Stopping.** A global law survives every legal observation. If every
   generator of the final fit is globally valid, linearity gives the
   opposite inclusion. The spaces coincide by `finish`.

`optimal` proves the lower bound for every alternative list of legal
observations starting from the same fit. `cost` states the exact count
d − r − k, where r counts independent training rows and k is the global
law dimension. This is a theorem about completed, exact traces. It does
not prove that Z3 will terminate, certify the implementation, price oracle
access or imply that the same bound applies to a noisy experiment.

## Audit the correspondence

Run from the repository root, with Python 3.12 and the pinned Lean toolchain.

```sh
lake build
mkdir -p build
lake env lean Audit.lean > build/audit.txt
lake env lean --run AuditTraffic.lean > build/traffic.csv
lake env lean --run AuditWorked.lean > build/worked.csv
python tools/check_lean.py
```

The [audit](../Audit.lean) prints dependencies of each named theorem and
supporting lemma. The [checker](../tools/check_lean.py) rejects an
unexpected dependency, a missing theorem or a duplicate. It permits only
the standard propext, Classical.choice and Quot.sound axioms.

The second check compares all 64 six-cell states with the independent
Python archive. The third probes every formal collision row on each unit
vector. A permutation of the features would be visible even if the energy
residual happened to match. It compares the rows, the two proposals and the
residual with the restricted impact trial at seed 0. These are executable
checks of correspondence. Rebuild all 512 traces separately with
`python -m discovery.audit`.

## Other entry points

- [Laws.lean](Laws.lean) derives physical identities, defects, flux
  cancellation and trajectory composition.
- [Complete](Complete/) proves the exact coefficient constraints for
  eight original dictionaries over the stated domains.
- [Traffic.lean](Traffic.lean) classifies every conserved observable on
  the six-site systems and proves the cubic separation is minimal.
- [Box.lean](Box.lean) and [Ephemeris.lean](Ephemeris.lean) prove rational
  interval separations for the two-date orbital examples. The coordinate
  bounds are sensitivity assumptions chosen for the study.
