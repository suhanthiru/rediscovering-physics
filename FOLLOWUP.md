# Exploratory follow-up · tool-assisted selection

This plan follows the primary study. The 3B model had zero successes across
120 paired trials, motivating a diagnostic. The 7B run was still in progress
when this plan was written. Do not pool these results with the primary study.

**Question.** If a tool performs the arithmetic, can a model choose a useful
guess from several expressions that all fit? Can a much simpler chooser match
it? This isolates selection from raw coefficient generation. It also tests
whether the numerical task has been delegated almost entirely to the tool.

Use the same 120 positive-system trials, column permutations and four-turn
budget. Fit the exact null space of the shuffled observed rows. Offer a
randomly ordered basis of primitive integer vectors, with no target names
or physical labels. The basis can omit the true vector when the training
space is underdetermined. On each failure append a Z3 counterexample and
recompute. Compare the local 7B model, uniform random choice, and a fixed
minimum-support then minimum-L1 rule. All see the same initial menu.
Use the same sole candidate without a model call when only one remains.
If a response has no valid index it consumes a turn. Preserve the menus,
response text and witnesses. Charge every solver proposal, including a
forced choice, against the budget. Report successful trials, the frequency
of forced choices, and success when the first menu included an invariant.
Retain negative outcomes.

This arm has access to a powerful calculation tool, plus coefficients
outside the raw proposal range. A difference from the main study cannot
be attributed to model intelligence alone. The appropriate baseline is a
different chooser with the same tool.
