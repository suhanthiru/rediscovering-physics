"""Rebuild the vector PDF with python -m paper.build from the project root."""

from fractions import Fraction as Q

import numpy as np

from .appendix import expansion, ring_laws
from .figures import collision, data, gains, orbital, table, traffic
from .layout import GITHUB, INK, MUTED, PDF, TEAL, Page, X


def opening(p):
    p.page(
        "Research note   /   01",
        [
            ("Repository", GITHUB),
            ("Study plan", "PROTOCOL.md"),
            ("Evidence index", "results/README.md"),
            ("Collision proof", "Physics/Worked.lean"),
        ],
    )
    p.text(X, p.y + 29, "Rediscovering Physics", "h", 29, INK)
    p.text(X, p.y + 57, "What can a counterexample teach?", "t", 18, TEAL)
    p.text(
        X,
        p.y + 81,
        "Suhanraj Thirumal     /     AI-assisted technical study     /     December 2026",
        "s",
        9.5,
        MUTED,
    )
    p.y += 103
    p.paragraph(
        "Four elastic collisions can make kinetic energy look like a universal law. Give a verifier one chance to choose the next collision, and it can expose the mistake. Can a learner use that information?",
        style="h",
        size=11.7,
        leading=17.3,
        after=13,
    )
    collision(p)
    p.caption(
        "Figure 1. Two masses, 1 and 2, collide on a line. The arrows show signed velocities. With no rebound they leave at the common velocity −2/3. Momentum P stays at −2. Twice the kinetic energy falls by 2/3. This is the actual Z3 witness for the restricted impact run with seed 0."
    )
    p.heading("What the comparison found")
    p.paragraph(
        "We searched for conservation laws in eight finite sets of candidate expressions. Exact regression recovered the full space in 512 of 512 trials with counterexamples and 484 with random observations. A rank argument explains the first result. A calculation over finite row spaces accounts for where random sampling failed."
    )
    p.paragraph(
        "Two local language models saw shuffled numerical changes without an equation or a system name. Giving them counterexamples produced no net gain in verified answers. With an exact algebra tool, the larger model solved 109 of 120 tasks. A rule that preferred sparse expressions solved 113. The evidence gives little reason to credit the model alone."
    )
    p.heading("Where the result stops")
    p.paragraph(
        "The recovered volume balance transfers to a 128 × 128 excavation simulation. The orbital law fails an exact consistency test on NASA/JPL ephemerides under two chosen error bounds. We supply two-date witnesses and machine-checked proofs of their separation. This tests how far the model assumptions carry."
    )
    p.caption(
        "This independent technical report includes public code, data and protocols. It has not undergone peer review. The records preserve failed hypotheses for inspection."
    )


def systems(p):
    p.page(
        "01   /   Problem and scope",
        [
            ("Steps", "discovery/systems.py"),
            ("SMT encoding", "discovery/verifier.py"),
            ("Identities", "Physics/Laws.lean"),
            ("Certificates", "results/README.md"),
        ],
    )
    p.title("A law is a claim about every step")
    p.paragraph(
        "Let T(s,a) be a specified transition from state s with inputs a. Supply a feature map φ with d coordinates. A coefficient vector c defines a conserved quantity exactly when its dot product with every admissible feature change vanishes."
    )
    p.equation(
        "Δφ = φ(T(s,a)) − φ(s)                       c · Δφ = 0    for all allowed (s,a)"
    )
    p.paragraph(
        "Exclude the zero vector as an answer and omit a constant column. Laws form a vector space including zero. We seek a basis. Multiplicative copies count once. A zero-dimensional result rules out a nonzero law only in that dictionary."
    )
    p.table(
        ["System", "Features", "d", "Rank", "Basis of conserved quantities"],
        [
            ["Excavation", "A₂(V,C,D)", 6, 5, "V + C − D"],
            ["With spill", "A₂(V,C,D)", 6, 6, "None"],
            ["Central kick", "P₂(x,y,u,v)", 14, 13, "xv − yu"],
            ["Explicit Euler", "P₂(x,y,u,v)", 14, 14, "None"],
            ["Elastic impact", "A₃(u,v)", 6, 4, "u + 2v    and    u² + 2v²"],
            ["Variable impact", "A₃(u,v)", 6, 5, "u + 2v"],
            ["Ring traffic", "Six sites", 6, 5, "Sum of all six occupancies"],
            ["Open traffic", "Six sites", 6, 6, "None"],
        ],
        [107, 96, 34, 49, 232],
        ["left", "left", "right", "right", "left"],
        rowh=19.5,
    )
    p.caption(
        "Table 1. Aₖ includes each variable’s powers from 1 through k without mixing variables. P₂ includes every monomial of degree one or two, including cross terms. Rank is the span dimension of all admissible changes. The number of basis laws equals d minus rank."
    )
    p.heading("The four families")
    p.paragraph(
        "Excavation. A cut q adds q to total bank cut C and rq to loose deposit D. Terrain volume V changes by (r−1)q−b. Require V ≥ q ≥ 0, C,D ≥ 0 and 1 ≤ r ≤ 2. Spill b is zero in the ledger and ranges from zero through q in the control."
    )
    p.paragraph(
        "Orbit. For position r = (x,y) and velocity w = (u,v), apply w′ = w − kr and r′ = r + hw′, with k ≥ 0 and h > 0. Using the old w in the drift gives L′−L = hkL for L = xv−yu. Both scalars can change each step."
    )
    p.paragraph(
        "Impact. Incoming velocities satisfy u ≥ v. Set j = (1+e)(u−v)/3, then u′ = u−2j and v′ = v+j. Restitution is either fixed at one or varies over [0,1]."
    )
    p.paragraph(
        "Traffic. Six binary sites update in parallel. A particle moves right if the next site was empty. The ring wraps around. In the open system the last particle can exit and no particle enters."
    )


def proof(p):
    p.page(
        "02   /   Exact synthesis",
        [
            ("Learner", "discovery/search.py"),
            ("Replay", "discovery/audit.py"),
            ("All 512 trials", "results/symbolic/recovery.csv"),
            ("Proposition 1 in Lean", "Physics/Progress.lean"),
        ],
    )
    p.title("Each refutation raises rank by one")
    p.paragraph(
        "Stack the observed changes into a matrix M. Start with four rows. Compute an exact rational null-space basis by elimination. Clear denominators, divide by the common divisor, and orient the first nonzero coefficient positively. Try smaller support first, then smaller absolute coefficient sum."
    )
    p.paragraph(
        "For each unverified basis vector c, Z3 asks whether an allowed transition has c · Δφ ≠ 0. A satisfying assignment must replay in the concrete simulator. Append its row and refit. Cache universal successes. An inconclusive solver result stops the exact run. A complete pass over the basis ends the search."
    )
    p.heading("Proposition 1   /   Exact observation cost")
    p.paragraph(
        "Let r be the initial rank, d the width and k the true invariant dimension. With a decisive oracle returning admissible exact witnesses, the procedure makes exactly d−r−k refutations. This is the minimum number of new rows needed to identify the full kernel by observations alone.",
        style="i",
    )
    p.paragraph(
        "Proof. Every observed row annihilates every true law. A refuting row has nonzero dot product with a vector in the current kernel. It cannot lie in the observed row span, so rank rises by exactly one. If a basis passes, linearity verifies its span. The two inclusions force equality. At termination rank is d−k. A single additional observation can raise rank by at most one. □"
    )
    p.paragraph(
        "Lean checks both bounds for arbitrary finite rational dictionaries. In Figure 1, d = 6, r = 4 and k = 1. One more observation is necessary and sufficient. The oracle sees the transition rule and may spend substantial time finding that row."
    )
    p.heading("Paired results at equal observation budgets")
    rows = table("symbolic/recovery.csv")
    keys = ["a0", "p2", "a2", "p4", "a4", "passive_final", "active_final"]
    values = [sum(r[k] == "0" for r in rows) for k in keys]
    assert values == [25, 260, 339, 331, 384, 484, 512]
    assert sum(int(r["queries"]) for r in rows) == 2227
    assert sum(int(r["refutations"]) for r in rows) == 1843
    p.table(
        ["Full kernel recovered", "Start", "+2 rows", "+4 rows", "+d rows"],
        [
            ["Passive sampling", values[0], values[1], values[3], values[5]],
            ["Counterexamples", values[0], values[2], values[4], values[6]],
        ],
        [192, 72, 82, 82, 90],
        high=(4,),
    )
    p.caption(
        "Table 2. Counts out of 512. Each of eight systems has 32 seeds under restricted and broad initial sampling. Further passive draws always use the broad generator. d is 6 or 14. After convergence the achieved rank is carried forward."
    )
    p.paragraph(
        "Across 2,227 queries the verifier produced 1,843 refutations and 384 universal successes. At each trial’s actual final active observation count, passive sampling had recovered 372 spaces. The early stop comparison is descriptive. It uses a stopping time determined by the active arm."
    )
    p.caption(
        "The three controls count as successes only if the learner eliminates every candidate. All 28 final passive misses were in the two traffic systems. The remaining excess dimension totaled 29."
    )


def finite(p):
    p.page(
        "03   /   Passive sampling",
        [
            ("Exact path counts", "results/symbolic/traffic-exact.csv"),
            ("Recurrence", "discovery/traffic.py"),
            ("Enumeration tests", "tests/test_transfer.py"),
        ],
    )
    p.title("How often will a random sample fail?")
    p.paragraph(
        "The automata have only 64 states. Ten independent draws still allow 64¹⁰ histories. Count histories by the row space they generate. Different paths with the same span have identical future rank behavior."
    )
    traffic(p)
    p.caption(
        "Figure 2. Vertical scale is percent with complete recovery. Lines show exact probabilities. Circles show observed fractions. In the open system, a particle leaving the last site supplies evidence absent from a closed ring. Even ten broad observations can miss a required direction."
    )
    p.heading("A finite recurrence")
    p.paragraph(
        "For a distribution of possible rows let m(v) be the count of inputs yielding normalized direction v. The zero row has its own key. Begin with one path at the zero space. For each space S of weight N(S), add N(S)m(v) to the weight of span(S,v). Normalize only at the end. Use primitive reduced echelon rows as canonical keys."
    )
    p.paragraph(
        "The first four draws use either six one-particle configurations or all 64 states. Subsequent draws use all states. For active acquisition, sum the initial masses with rank at least the target rank minus the remaining row budget. Proposition 1 makes the witness order irrelevant."
    )
    last = [r for r in table("symbolic/traffic-exact.csv") if r["extra"] == "6"]
    misses = sum(32 * (1 - float(r["passive"])) for r in last)
    assert 30.28 < misses < 30.30
    p.paragraph(
        f"After six extra rows, passive recovery probabilities are 88.17% and 91.14% for the ring, 57.12% and 68.92% for the open system, restricted then broad. The expected number of misses is {misses:.2f} across 128 trials. We observed 28. The open broad calculation compresses 2⁶⁰ paths into 1,467 final spaces."
    )


def agents(p):
    p.page(
        "04   /   Language models",
        [
            ("Direct protocol", "INFERENCE.md"),
            ("Follow-up plan", "FOLLOWUP.md"),
            ("Calls and replay", "results/models/README.md"),
            ("Estimates", "results/models/summary.json"),
        ],
    )
    p.title("Did the model use the feedback?")
    p.paragraph(
        "Local Qwen2.5 Instruct models received four rows of exact feature differences in shuffled column order. They had four proposals to find one verified law, with integer coefficients from −3 to 3. Each model saw five positive systems × two regimes × twelve seeds. All three arms shared the first answer."
    )
    summary = data("models/summary.json")
    direct = [summary[f"qwen2.5:{n}b-instruct"] for n in [3, 7]]
    solved = [
        [g["arms"][k]["solved"] for k in ("fixed", "passive", "counterexample")]
        for g in direct
    ]
    assert solved == [[0, 0, 0], [4, 5, 4]]
    p.table(
        [
            "Direct proposals",
            "Fixed rows",
            "Random row",
            "Counterexample",
            "Actual calls",
        ],
        [
            [f"Qwen {n}B", *(f"{v}/120" for v in solves), f"{g['actual_calls']:,}"]
            for n, solves, g in zip([3, 7], solved, direct, strict=True)
        ],
        [126, 80, 94, 122, 96],
    )
    p.caption(
        "Table 3. Each follow-up is a fresh prompt, with either the same rows or one additional row after a failure. Earlier guesses are omitted. Invalid answers consume a turn and trigger a passive fallback when no witness exists. Shared first answers count once in the call total."
    )
    p.paragraph(
        "Only 12 of 2,367 generations fit even the displayed rows. Seven were verified, all in ring traffic. The other calls produced 2,344 refutations and 16 invalid answers. A shared success can solve three arms. For 7B, counterexample minus fixed had one win and one loss, with exact paired p = 1. The 3B run had no discordant pairs."
    )
    p.heading("Exploratory check   /   Supply the arithmetic")
    p.paragraph(
        "An exact tool now presents a shuffled basis of data-consistent vectors. The basis can omit a true law even when it spans it. Choose one vector, append a counterexample on failure, and recompute. A sole candidate consumes a turn without a model call. All three choosers use this tool on the same 120 trials."
    )
    gains(p)
    p.caption(
        "Figure 3. Cumulative successes out of 120. The sparse rule minimizes support, then absolute coefficient sum, then uses menu order. Final wins with a forced last choice numbered 46 for the rule, 48 for Qwen and 54 for random. The 7B chooser required 201 extra calls."
    )
    sel = summary["selection"]
    assert [sel["arms"][k]["solved"] for k in ("model", "random", "simple")] == [
        109,
        103,
        113,
    ]
    p.paragraph(
        "The first menu contained a law in 69 trials. Qwen found it immediately in 42, the rule in 40 and random choice in 32. By turn four all differences came from orbit, where they solved 13, 17 and 7 of 24. Against the rule, Qwen won one pair and lost five (−3.33 points, exact p = 0.219). The comparison cannot establish superiority."
    )
    p.caption(
        "This follow-up changed the proposal set and allowed larger coefficients. It was planned after observing the 3B failure. The direct-to-menu improvement cannot be interpreted as a causal effect of model reasoning."
    )


def measurement(p):
    p.page(
        "05   /   Measurement and transfer",
        [
            ("Noise trials", "results/symbolic/noise.csv"),
            ("Heightmap study", "results/terrain/README.md"),
            ("Step ledger", "results/terrain/steps.csv"),
        ],
    )
    p.title("Exact zeros are fragile")
    p.paragraph(
        "The rank argument assumes exact changes. To see how it fails, take 64 broad transitions per system and seed. Divide each change column by its root mean square and add independent Gaussian errors of standard deviation σ. Reuse one noise realization across levels for each trial."
    )
    p.paragraph(
        "Give an SVD estimator the true invariant dimension k. Compare its k smallest right singular directions to the true basis transformed into the same coordinates. The spectral norm of the projection difference gives the sine of the largest principal angle. This is an intentionally favorable estimator."
    )
    rows = table("symbolic/noise.csv")
    grid = []
    for scale in [0, 0.0001, 0.001, 0.01, 0.1]:
        group = [r for r in rows if r["true_dim"] != "0" and float(r["sigma"]) == scale]
        assert len(group) == 160
        median, upper = np.percentile(
            [float(r["max_angle_deg"]) for r in group], [50, 95]
        )
        count = sum(r["numerical_nullity"] == r["true_dim"] for r in group)
        grid.append(
            [
                str(scale),
                f"{count}/160",
                *(f"{a:.3f}°" if a > 0.0005 else "<0.001°" for a in [median, upper]),
            ]
        )
    p.table(
        ["Noise σ", "True nullity retained", "Median angle", "95th percentile"],
        grid,
        [90, 151, 128, 149],
        high=(1,),
        rowh=19,
    )
    p.caption(
        "Table 4. Pooled over 32 seeds on each of five positive systems. Numerical rank uses NumPy’s default threshold. Noise on normalized feature changes does not simulate a particular physical instrument. The other three systems have zero true nullity and no principal angle."
    )
    p.heading("Transfer to an excavation simulator")
    t = data("terrain/summary.json")
    assert (t["steps"], t["train"], t["test"]) == (2400, 720, 480)
    p.paragraph(
        "A second simulator applies excavation, placement and relaxation on a grid. Measure ΔV directly by differencing the heightmaps and multiplying by cell area. Read removed and placed volumes independently from the operation ledger. This avoids consuming its precomputed residual."
    )
    p.paragraph(
        "Fit on 720 flat and trench steps at expansion factors 1.15, 1.25 and 1.35. At 1.25 alone the matrix (ΔV, cut, deposit) has rank one. Varying expansion raises rank to two. The fitted vector, normalized on ΔV, agrees with (1, 1, −1) to 5 × 10⁻¹⁵."
    )
    p.table(
        ["Balance on 480 held-out steps", "Mean absolute error"],
        [
            ["Constant terrain volume", "22.18 L"],
            ["Fixed expansion of 1.25", "4.44 L"],
            ["Recovered balance, double precision", "< 10⁻⁹ L"],
            ["Same balance, heights rounded to 0.2 mm", "3.57 mL"],
            ["Same balance, heights rounded to 1 mm", "22.74 mL"],
        ],
        [333, 185],
        rowh=18,
    )
    p.caption(
        "Table 5. Test on slope and pile at 1.20 and 1.30. The remaining 1,200 observations contribute to the complete-grid check. Only the heights were rounded. This tests consistency of a simulator implementing volume balance. It provides no evidence about field accuracy or the geometry of the deposit."
    )


def ephemerides(p):
    p.page(
        "06   /   External falsification",
        [
            ("Plan", "TRANSFER.md"),
            ("NASA/JPL data and dates", "results/ephemeris/README.md"),
            ("Lean proofs", "Physics/Ephemeris.lean"),
        ],
    )
    p.title("Two dates can reject a constant")
    p.paragraph(
        "Compare the ideal law L = x vy − y vx with 7,308 NASA/JPL Horizons state vectors [6]. Use geometric positions and velocities relative to the Sun in the ecliptic J2000 frame, with daily TDB epochs from 2015-01-01 to 2025-01-01 inclusive. Each series has 3,654 entries."
    )
    orbital(p)
    p.caption(
        "Figure 4. Daily L relative to its own mean, in parts per million. The vertical scales differ. The dashed line marks the planned 2020 split. RMS daily changes are 67.93 ppm for Earth and 0.142 ppm for the barycenter. Both time segments separately reject constancy at both tolerances."
    )
    p.heading("A test that allows reporting error")
    p.paragraph(
        "Allow each position coordinate to vary independently by ε au and each velocity by ε au/day. Each product reaches its extrema at corners. The two products use disjoint variables, so subtracting their intervals yields the attainable level interval [lᵢ,uᵢ]. Each epoch can move independently."
    )
    p.paragraph(
        "Write A = max lᵢ and B = min uᵢ. A > B rejects a shared level. The least possible maximum distance to one level is max(0,(A−B)/2). The two extremal intervals force it, and their midpoint attains it by projection onto each interval."
    )
    evidence = data("ephemeris/summary.json")
    grid = []
    for target, name in [("earth", "Earth"), ("emb", "Barycenter")]:
        obs = evidence[target]["full"]
        box = obs["boxes"]["1e-7"]
        defect = float(Q(box["minimum_max_abs_defect"])) * 1e6 / obs["mean"]
        grid.append(
            [
                name,
                f"{obs['range_ppm']:.2f}",
                box["largest_lower_date"],
                box["smallest_upper_date"],
                f"{defect:.2f}",
            ]
        )
    p.table(
        ["Target", "Range, ppm", "Date of A", "Date of B", "Min. error, ppm"],
        grid,
        [101, 99, 100, 100, 118],
        rowh=19,
    )
    p.caption(
        "Table 6. Wider boxes (ε = 10⁻⁷). At 10⁻¹² the minimum errors rise to 489.38 and 12.15 ppm. We chose both radii for this study. They are unrelated to JPL uncertainty estimates. The DE441 ephemeris is a numerical product. This test cannot identify a cause for the departures."
    )
    p.paragraph(
        "Z3 checked the eight real variables for every pair. Lean proved the four full-period separations over rationals. Neither result contradicts the theorem for the chosen kick and drift. Its assumptions need not hold for a multi-body ephemeris."
    )


def methods(p):
    p.page(
        "07   /   Methods and uncertainty",
        [
            ("Protocol", "PROTOCOL.md"),
            ("Sampling", "discovery/systems.py"),
            ("Analysis", "discovery/analysis.py"),
            ("Model logs", "results/models/README.md"),
        ],
    )
    p.title("What was held fixed?")
    p.paragraph(
        "The public design and inference settings precede model collection. The menu follow-up, finite-state probability calculation and transfer studies are exploratory. The ephemeris test has a separate plan committed before fetching vectors. These records are time-ordered design notes without third-party registration."
    )
    p.heading("Initial conditions and holdouts")
    p.table(
        ["Family", "Restricted sample", "Broad sample"],
        [
            ["Ledger", "r = 1.25, no loss", "r on {1, 1.25, 1.5, 1.75, 2}"],
            ["Orbit", "k = 0", "k in {0, 1, 2, 3}"],
            ["Elastic", "u = 2s, v = −s", "Ordered integer velocities"],
            ["Variable impact", "e = 1", "e on {0, 0.25, 0.5, 0.75, 1}"],
            ["Traffic", "One particle", "Uniformly random bits"],
        ],
        [109, 177, 232],
        ["left"] * 3,
        rowh=19,
    )
    p.caption(
        "Table 7. Sample independently with replacement. In the broad leak task spill is an integer from 0 to q. Every exact trial checks its final basis on 32 additional broad transitions. These samples do not set the stopping condition or certify universal validity. Full integer ranges and draws are in the repository."
    )
    p.heading("Uncertainty belongs to the comparison")
    p.paragraph(
        "The direct endpoint is one verified law by turn four. Contrast counterexamples with fixed observations inside each matched trial. Exact two-sided binomial tests condition on the discordant pairs under exchangeability. Dependence across prompts can undermine that assumption. Treat these tests as descriptive."
    )
    p.paragraph(
        "Resample all twelve seed blocks with replacement 20,000 times, preserving systems, conditions and models inside a block. For the 7B direct comparison, opposite discordant pairs cancel inside the same block. The resulting 95% percentile interval [0,0] is degenerate. A second bootstrap within system and regime gives [−2.5, 2.5] percentage points. Neither demonstrates equivalence."
    )
    p.paragraph(
        "Under menu selection the model minus sparse-rule interval is [−6.67, 0] points. Against random choice the estimate is +5 points with [−0.83, 10.00]. The prompts reuse trajectories and the model settings are fixed. We make no inference about a population of systems or language models."
    )
    p.heading("Decoding and reproducibility")
    p.paragraph(
        "Ollama 0.40.26 ran Q4_K_M weights locally with a 2,048-token context, temperature 0.7, top-p 0.9 and structured JSON. Generation limits were 128 tokens for vectors and 64 for menu indices. The two experiments used 2,568 calls. Archived prompts, seeds, model digests and completions permit exact rescoring. A new generation can differ."
    )


def references(p):
    p.page(
        "08   /   Evidence and references",
        [
            ("Proof audit", "Audit.lean"),
            ("Automation", ".github/workflows/check.yml"),
            ("Build this report", "paper/README.md"),
        ],
    )
    p.title("What can be checked independently?")
    p.paragraph(
        "For every system, a finite set of admissible transitions certifies a lower bound on row rank. SymPy matches polynomial coefficients or exhausts all 64 configurations, and Z3 searches for violations of the basis over the specified domain. Independent valid vectors and independent rows add up to the dictionary width. This proves completeness in the supplied space."
    )
    p.paragraph(
        "Lean checks Proposition 1, the worked collision, eight dictionary classifications, physical identities, four orbital witnesses and the six-cell results. The audit checks the dependencies of all 70 named theorems and lemmas. The formal specifications still share modeling choices. A mistake in those choices can survive every proof."
    )
    p.heading("Reproduce without a GPU")
    p.table(
        ["From the repository root", "Evidence checked"],
        [
            ['python -m pip install -e ".[test]"', "Install dependencies first"],
            ["python -m pytest -q", "Simulator, certificates, sources and transfer"],
            ["python -m discovery.audit", "Every exact trial and reported rank"],
            ["python -m discovery.archive", "Every model decision and solver verdict"],
            ["lake build", "Compile the Lean proofs with 4.24.0"],
            ["lake env lean Audit.lean", "Inspect the dependencies of each theorem"],
        ],
        [227, 291],
        ["left", "left"],
        size=9.4,
        rowh=19,
    )
    p.caption(
        "The offline checks establish consistency with archived inputs. They cannot establish the provenance of a model completion, validate the simulator against nature, or infer the laws outside the stated feature sets."
    )
    p.heading("Relation to prior work")
    p.paragraph(
        "This experiment adapts counterexample-guided synthesis [1] and data-driven invariant checking [2] to feature differences. Data-driven discovery of conserved quantities [3] and equation-informed methods [4] address related problems. Here we supply the dictionary and give a verifier the transition. Shuffling features limits naming cues raised by equation-discovery benchmarks [5]. It cannot exclude memorized patterns."
    )
    for n, (names, title, url) in enumerate(
        [
            (
                "Solar-Lezama et al. (2006)",
                "Combinatorial Sketching for Finite Programs",
                "https://people.csail.mit.edu/asolar/papers/Solar-LezamaTBSS06.pdf",
            ),
            (
                "Sharma et al. (2013)",
                "A Data Driven Approach for Algebraic Loop Invariants",
                "https://theory.stanford.edu/~aiken/publications/papers/esop13.pdf",
            ),
            (
                "Kaiser, Kutz & Brunton (2018)",
                "Discovering conservation laws from data for control",
                "https://arxiv.org/abs/1811.00961",
            ),
            (
                "Liu, Madhavan & Tegmark (2022)",
                "AI Poincaré 2.0",
                "https://arxiv.org/abs/2203.12610",
            ),
            (
                "Shojaee et al. (2025)",
                "LLM-SRBench",
                "https://arxiv.org/abs/2504.10415",
            ),
            (
                "NASA/JPL Solar System Dynamics",
                "Horizons manual and vector definitions",
                "https://ssd.jpl.nasa.gov/horizons/manual.html",
            ),
        ],
        start=1,
    ):
        p.text(X, p.y + 9, f"[{n}]  {names}", "s", 8.5, MUTED)
        p.link(X + 181, p.y + 9, title, url, 8.2)
        p.y += 15
    p.y += 7
    p.caption(
        "Study code, formalizations, analysis and report were produced with OpenAI Codex. The project does not claim priority for the learning algorithm or for any known physical identity."
    )


def main(path=PDF):
    page = Page(path)
    for section in [
        opening,
        systems,
        proof,
        finite,
        agents,
        measurement,
        ephemerides,
        methods,
        references,
        ring_laws,
        expansion,
    ]:
        section(page)
    page.save()


if __name__ == "__main__":
    main()
