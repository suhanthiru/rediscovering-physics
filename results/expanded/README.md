# When a larger dictionary changes the answer

[Exploratory plan](../../DICTIONARIES.md) · [Exact ranks](dimensions.csv) ·
[64 states](states.csv) · [Lean proofs](../../Physics/Traffic.lean) ·
[Source](../../discovery/expanded.py)

The main experiment learned only particle count on a six-cell traffic ring.
Two cars can have the same count and permanently different spacing.
How much extra algebra does a learner need to distinguish them?

## One cubic is enough

Write the six binary occupancies as a,b,c,d,e,f. Update all six together.
A particle moves one site to the right iff the target was empty. On the
ring f is followed by a. In the open version the last occupied site exits
and no new particle enters. Set

```text
N = a+b+c+d+e+f
J = ad+be+cf + abc+bcd+cde+def+efa+fab + ace+bdf
K = adbe+adcf+becf
```

J counts occupied opposite pairs, consecutive triples and alternating
triples. K counts pairs of fully occupied diameters. The ring preserves
all three. For **100100** the two particles are opposite and J = 1.
For **101000** the particles have a different spacing and J = 0. Their
periods are three and six, respectively. Both have N = 2.

No invariant quadratic polynomial with rational coefficients separates
that pair. For a quadratic q on a binary cube, the mixed third difference
vanishes. With bit strings read as unsigned integers,

```text
q(52) − q(56) = q(36) − q(40) + q(20) − q(24) + q(8) − q(4).
```

The pairs (52,56), (20,24) and (8,4) have the same N and J within each
pair, and reach the same recurrent component. Their three differences
vanish for any invariant. Thus q(36) = q(40). Lean checks this conclusion
directly from arbitrary quadratic coefficients, alongside the separating
cubic. On binary inputs squares reduce to the original variable.

## The classification goes beyond polynomials

A deterministic finite transition graph has one cycle in each weakly
connected component. Every invariant is constant on that entire component.
The file [states.csv](states.csv) lists each state, both successors, its
representative on the ring and the path length to that representative.

| N | J | K | Representative | Period | States in component |
|---:|---:|---:|---|---:|---:|
| 0 | 0 | 0 | 000000 | 1 | 1 |
| 1 | 0 | 0 | 000001 | 6 | 6 |
| 2 | 0 | 0 | 000101 | 6 | 12 |
| 2 | 1 | 0 | 001001 | 3 | 3 |
| 3 | 1 | 0 | 010101 | 2 | 20 |
| 4 | 3 | 0 | 010111 | 6 | 12 |
| 4 | 2 | 1 | 011011 | 3 | 3 |
| 5 | 6 | 1 | 011111 | 6 | 6 |
| 6 | 11 | 3 | 111111 | 1 | 1 |

The pair (N,J) separates all nine components. Therefore **every conserved
observable is a function of (N,J)**. Lean checks the two directions for
any output type. The additional quartic direction is linearly independent
of N, N², N³, N⁴ and J. Its value can
already be calculated from the pair,

```text
24 K + 12 N J = 24 J + N(N−1)²(N−2).
```

K contributes no additional class information. With an open right edge,
every input reaches the empty configuration in at most eleven steps.
The all-ones input takes eleven. Only constant observables survive.

## Exact sensitivity to degree

Each entry counts independent nonconstant directions for a complete
dictionary including all mixed monomials through the indicated degree.
Use square-free monomials on the binary cube. No constant column is included.

| System | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Excavation | 1 | 2 | 3 | 4 | — | — |
| With spill | 0 | 0 | 0 | 0 | — | — |
| Central kick | 0 | 1 | 1 | 2 | — | — |
| Explicit Euler | 0 | 0 | 0 | 0 | — | — |
| Elastic impact | 1 | 3 | 5 | 8 | — | — |
| Variable impact | 1 | 2 | 3 | 4 | — | — |
| Ring | 1 | 2 | 4 | 6 | 7 | 8 |
| Open | 0 | 0 | 0 | 0 | 0 | 0 |

For cap d ≤ 6 on the ring, the basis comprises N through Nᵈ, plus J
from degree three and K from degree four. The code verifies linear
independence by evaluating these functions on all 64 states. It separately
forms the complete feature-change matrix and checks its exact rank. The
63 nonconstant square-free functions at degree six span everything
vanishing at the empty state, which leaves eight invariant directions.

## What happens at arbitrary degree in the continuous systems?

These are mathematical derivations, with exact coefficient checks up to
degree four. The Lean classifications of continuous systems cover the
primary dictionaries only. Work over real polynomial observables.
All transition identities hold on a domain with nonempty interior in
the free real variables. An identically zero polynomial on such a domain
vanishes everywhere. This justifies the parameter substitutions below.

**Ledger.** Use coordinates B = V+C−D, C and D. An allowed transfer
increments the last two by (q,rq) and keeps B fixed. These translations
range over a set with interior in the plane. The polynomial identity in
the increments extends to arbitrary translations, leaving only polynomials
in B. With independent spill b the increment becomes (−b,q,rq) in these
coordinates. The image has interior in three dimensions, leaving constants.

**Impact.** Change coordinates to P = u+2v and w = u−v. They map to P
and −ew. At e = 1 only even powers of w can occur. All invariants are
polynomials in P and w². If e varies, setting e = 0 shows independence
of w. Energy is another possible generator in the elastic case since
3(u²+2v²) = P² + 2w².

**Orbit.** Stack position and velocity as rows of a two-by-two matrix R.
A kick and drift left-multiply R by the product of an upper and a lower
unit shear. Setting one parameter to zero isolates either shear, with
arbitrary real coefficient by polynomial continuation. These generate
SL(2) by row elimination. Explicitly U(a)L(−1/a)U(a) gives the matrix
with off-diagonal entries a and −1/a and diagonal zero. Multiplying it
by the same expression at −1 yields diag(a,1/a). Together with ordinary
row additions these allow any determinant-one reduction.

For nonsingular R, diag(1,det R) R⁻¹ has determinant one. Every invariant
therefore equals its value at diag(1,det R), a polynomial in det R alone.
The identity extends to singular matrices by continuity. Conversely all
such polynomials survive because the step preserves the determinant.
For explicit Euler the same isolated shears occur, but the determinant
scales by 1+hk. Setting h=k=1 forces f(2L)=f(L) for all L, leaving only
a constant. These results concern the specified parameter families.
Fixing one force law could change the answer.

## Recheck

```sh
python -m discovery.expanded
python -m pytest -q tests/test_expanded.py
lake build
lake env lean Audit.lean
lake env lean --run AuditTraffic.lean
```

The [CI workflow](../../.github/workflows/check.yml) compares Lean output
to the Python catalogue, validates the dependency list and rejects
unrecognized axioms. The classification concerns precisely six cells and
the specified update rule. This post-study analysis is separate from
the 512 symbolic trials and does not claim priority for any invariant.
