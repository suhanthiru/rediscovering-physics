# Offline replay

The direct study and the exploratory selection diagnostic are separate.
Read [the design](../../PROTOCOL.md), [inference settings](../../INFERENCE.md)
and [follow-up plan](../../FOLLOWUP.md) before interpreting the outcomes.

| File | Contents |
|---|---|
| [direct.jsonl.gz](direct.jsonl.gz) | 240 matched trials, both model digests, prompt text, seeds, raw generations, outcomes and witnesses |
| [selection.jsonl.gz](selection.jsonl.gz) | 120 tool-assisted trials with every menu and the three choosers |
| [trials.csv](trials.csv) | One row per arm, including forced final choices |
| [summary.json](summary.json) | Success curves, failure counts, paired contrasts and uncertainty |

```sh
python -m discovery.archive
python -m discovery.analysis
```

The first command replays the logged responses. It checks the generated prompts,
decoded answers, admissibility of the witness, solver verdict and branch history.
A refutation need not use the same witness on a fresh Z3 run. The recorded
point must independently give a nonzero change. Replaying checks consistency
and scoring, without attempting to authenticate model provenance.

Each first response is shared across the three direct arms. Raw call counts
exclude duplicate uses. The subsequent model calls are separate, even when two
prompts happen to agree. First-prompt success therefore contributes to all three
arms. An automated tool choice with one option counts as a proposal and costs
zero model calls.

Each paired difference is left minus right. The primary bootstrap resamples
12 complete seed blocks 20,000 times. A zero-width interval can occur when
opposite differences cancel inside the same block. It should not be interpreted
as certainty. A secondary stratified bootstrap samples paired prompts within
each system and condition, keeping model pairs together. Exact conditional
binomial tests use discordant trial counts. Pooled tests are descriptive because
models share observations. There is no inference over a population of systems.

To regenerate rather than replay, collect the two direct model runs with
`python -m discovery.collect`, then the selection study with
`python -m discovery.selection`. Package only complete local runs with
`python -m discovery.archive --pack`. This replaces the archives after
validation, so use a fresh working tree.
