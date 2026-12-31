# Experiment plan · version 1

This is a prospective design note committed before the model comparison. It is
a public, time-ordered record of choices, not a third-party registration.
Add deviations in a separate log. Keep missed predictions and failures.

## Question

Given only a few exact before/after observations and an anonymous dictionary of
features, does receiving a **specific transition that falsifies a proposal**
improve recovery of a universally valid law? How much of the effect is due
to seeing more observations?

A law is a nonzero, homogeneous linear combination of feature differences
that vanishes on **every allowed single step**. Products and powers in the
dictionary allow nonlinear laws in the original variables. The predictor
never sees an equation of motion. The verifier does. This is a study of
invariant synthesis for known simulators, with a deliberately restricted
hypothesis class. There is no claim of discovery from experimental physics.

## Systems

| Family | Transition | Potential confound in a limited sample |
|---|---|---|
| Excavation | Finite material ledger with variable expansion on deposit | A single expansion factor makes two quantities proportional |
| Orbit | Planar central impulse followed by drift | Free flight preserves both velocity coordinates |
| Impact | Two masses in a 1D collision, elastic or with variable restitution | Elastic-only observations obscure loss |
| Traffic | A conservative binary cellular automaton with periodic boundaries | A single moving particle hides interaction effects |

Use separate elastic and variable-restitution tasks. Include a leaky ledger,
a non-symplectic orbital step and an open boundary as negative controls.
Use rational or integer arithmetic throughout the exact comparison. Each
reported theorem must state its transition, features and domain. The
excavation ledger is an abstraction of the
[terrain simulator](https://github.com/suhanthiru/terrain-world-model/tree/c6c217fd9cb3b64cf26229b4b52e7393e95704c5).
Check it against independent numerical simulation separately.

## Frozen comparisons

* Use four initial transitions per task and seed. Compare broad versus
  restricted training conditions. Hold out a fresh broad sample for prediction
  checks. Generate data with seed-local generators. Never score an empirical
  fit as a proof.
* Symbolic study. Use 32 seeds (0–31), both conditions, all tasks. Compare
  exact linear-in-features symbolic regression on the initial sample, passive
  acquisition of fresh observations, and active counterexample-guided
  acquisition. Report full-space recovery versus additional observations,
  dimension errors, and individual traces. Budget one extra observation per
  dictionary dimension. Quantify the failure mode under measurement error in a
  separate sensitivity study.
* Language model study. Use locally available Qwen2.5 Instruct 3B and 7B
  models, seeds 0–11, both conditions, the five positive tasks. Randomize
  dictionary order per pair. Give identical first prompts and share the
  first proposal. Allow four proposals total. Compare repeated proposals
  from the same observations, a new random observation after failure, and a
  verifier-supplied counterexample after failure. No method receives the
  target law or a simulator equation. A run stops at its first verified
  nontrivial candidate. Invalid output, zero vectors and repeats cost a turn.
  Log raw generations. Retry infrastructure errors separately.
* Primary language-model outcome is the paired difference in the proportion
  of trials with at least one verified law by turn four, counterexamples
  versus fixed observations. Compare passive acquisition separately. Report
  per-task counts, exact paired sign tests and paired bootstrap intervals.
  Distinguish replication across prompt seeds from replication across
  physical systems. Treat task results as descriptive, with no claim about
  unseen task families or model populations.
* Primary symbolic outcome is the fraction recovering the entire true
  invariant space at matched observation budgets. A null space may contain
  false laws even when it also contains every true law. Include final
  residual dimension and cost. Separate rank arguments from empirical results.

## Falsification and audit

Treat timeout, unknown, invalid output and an actual counterexample as
different outcomes. Validate every counterexample by evaluating the concrete
step. Cross-check polynomial identities independently of the SMT query and
exhaust the finite automata. For each system, seek both upper and lower
bounds on the dimension of its invariant space. Replay recorded model
responses offline. Check proofs with a pinned Lean toolchain. Publish the
exact sample and model metadata, failures, generation commands and limitations.
