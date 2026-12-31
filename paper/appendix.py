"""Post-study sensitivity checks. Kept separate from the planned endpoints."""

from math import cos, pi, sin

from .figures import table
from .layout import INK, MIST, MUTED, ORANGE, RULE, TEAL, W, X


def rings(p):
    rows = {r["state"]: r for r in table("expanded/states.csv")}
    y = p.y
    p.rect(X, y, W, 127, MIST)
    for i, (initial, col) in enumerate([("100100", TEAL), ("101000", ORANGE)]):
        x = X + 123 + 267 * i
        r = rows[initial]
        p.text(x, y + 15, initial, "m", 9.7, INK, "center")
        # Rotate the two opposite locations so the count and spacing are legible.
        pts = [
            (x + 36 * sin(j * pi / 3), y + 63 - 36 * cos(j * pi / 3)) for j in range(6)
        ]
        for j, (a, b) in enumerate(pts):
            p.line(a, b, *pts[(j + 1) % 6], RULE, 1.4)
        for j, (a, b) in enumerate(pts):
            p.dot(
                a,
                b,
                5.6,
                col if initial[j] == "1" else "#ffffff",
                col if initial[j] == "1" else MUTED,
            )
        p.text(
            x,
            y + 119,
            f"N = {r['N']}     J = {r['J']}     Period {r['period']}",
            "b",
            9.1,
            col,
            "center",
        )
    p.line(X + W / 2, y + 14, X + W / 2, y + 113)
    p.y += 136


def ring_laws(p):
    p.page(
        "Appendix A   /   A missing invariant",
        [
            ("Expansion plan", "DICTIONARIES.md"),
            ("Every state", "results/expanded/states.csv"),
            ("Lean classification", "Physics/Traffic.lean"),
        ],
    )
    p.title("Two cars, two different futures")
    p.paragraph(
        "A small dictionary can make the correct answer look more complete than it is. Particle count is the only linear invariant on the six-cell ring, up to scale. That answer misses a difference visible in its recurrent motion."
    )
    rings(p)
    p.caption(
        "Figure 5. On both rings the cars advance one cell clockwise per step. The opposite pair repeats after three steps. The other pair needs six. Read the bits clockwise from the top. Both states have the same count, so no function of count alone separates them."
    )
    p.heading("A conserved cubic")
    p.paragraph(
        "Write the six binary coordinates as a through f. Let N count particles, and let J count occupied opposite pairs, consecutive triples and alternating triples. The sum survives even when particles initially block each other."
    )
    p.equation("J = ad + be + cf + abc + bcd + cde + def + efa + fab + ace + bdf")
    p.paragraph(
        "The transition graph has nine components. In each component, repeated steps reach one selected representative. The pair (N,J) is preserved, and its nine possible values identify the components exactly. Thus a function with any output type is constant along every transition if and only if it factors through (N,J). Lean checks this equivalence on the six-site model."
    )
    p.heading("Why a quadratic cannot do it")
    p.paragraph(
        "Index each state by its six-bit integer, with a the high bit. Every multilinear quadratic q satisfies the following identity by cancellation. Binary squares reduce to linear terms."
    )
    p.equation("q(52) − q(56) = q(36) − q(40) + q(20) − q(24) + q(8) − q(4)")
    p.paragraph(
        "For an invariant the pairs (52,56), (20,24) and (8,4) each have equal values, because both members reach the same representative. Therefore q(36) = q(40). The two states in Figure 5 are 36 and 40. J separates them, so degree three is necessary and sufficient."
    )
    p.caption(
        "The quotient, separation and quadratic obstruction are proved in Lean. If the right boundary opens, all 64 states reach the empty state within 11 steps. The only invariants then are constants. This supplement concerns six sites and a particular synchronous rule."
    )


def expansion(p):
    p.page(
        "Appendix B   /   Dictionary sensitivity",
        [
            ("Derivations", "results/expanded/README.md"),
            ("Exact ranks", "results/expanded/dimensions.csv"),
            ("Recompute", "discovery/expanded.py"),
        ],
    )
    p.title("More terms, more information?")
    p.paragraph(
        "We repeated exact coefficient matching with every mixed monomial up to each degree cap. On binary sites use square-free terms and evaluate every state. This follow-up has 36 dictionaries. The original benchmark and model scores remain fixed."
    )
    rows = table("expanded/dimensions.csv")
    names = [
        ("dig", "Excavation"),
        ("leak", "With spill"),
        ("orbit", "Central kick"),
        ("euler", "Explicit Euler"),
        ("elastic", "Elastic impact"),
        ("impact", "Variable impact"),
        ("traffic", "Traffic ring"),
        ("open", "Open boundary"),
    ]
    grid = []
    for name, title in names:
        dims = [r["dimension"] for r in rows if r["system"] == name]
        grid.append([title, *dims, *(["—"] * (6 - len(dims)))])
    p.table(["Degree cap", 1, 2, 3, 4, 5, 6], grid, [158] + [60] * 6, rowh=17)
    p.caption(
        "Table 8. Dimensions after removing constants. Exact ranks were computed over the rationals. The continuous arguments below use polynomial identities over real variables. They are mathematical derivations, with computational checks through degree four."
    )
    p.heading("Generators for the continuous systems")
    p.paragraph(
        "Ledger. In coordinates (B,C,D), with B = V+C−D, cut and deposit vary over a set with interior in the last two coordinates. A polynomial identity there extends to all translations in that plane. Only polynomials in B survive. Independent spill adds a third translation direction, leaving constants."
    )
    p.paragraph(
        "Impact. In coordinates P = u+2v and w = u−v, the map is (P,w) → (P,−ew). Elasticity leaves every polynomial in P and w². With variable restitution, e = 0 removes dependence on w. Higher powers add dimensions without changing which states these coordinates can distinguish."
    )
    p.paragraph(
        "Orbit. Stack position and velocity as rows of a matrix R. Polynomial continuation lets us isolate upper and lower unit shears. They generate SL(2). For nonsingular R, a determinant-one map sends it to diag(1,det R), so every invariant is a polynomial in det R. Extend by continuity. Explicit Euler also allows a step doubling the determinant, forcing that polynomial to be constant."
    )
    p.heading("An extra direction can contain redundant information")
    p.paragraph(
        "On the ring, K = adbe + adcf + becf counts pairs of filled diameters. It is independent of N through N⁴ and J in a linear basis. Yet its value is fixed by the pair. The following identity holds on all 64 states."
    )
    p.equation("24K + 12NJ = 24J + N(N−1)²(N−2)")
