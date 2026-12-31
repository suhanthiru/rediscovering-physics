# Evidence map

Start with `python -m discovery.audit` to recompute every symbolic trial
without running the learner. The checker uses SymPy to reconstruct the
null spaces at every budget, simulates the recorded witnesses and rechecks
all positive claims with Z3. It compares all populated CSV cells, including
the 32-sample holdout per trial, and checks for missing or repeated trials.

The [protocol](../PROTOCOL.md) defines the paired conditions. Each JSON
certificate lists the feature order, independent observations, basis vectors
and their readable expressions.

- [Certificates](certificates/) can be regenerated with
  `python -m discovery.certificates`. The verifier checks every witness by
  recalculating the step, checks the exact rank of the witness matrix, then
  checks candidate independence and universal validity.
- [Symbolic results](symbolic/recovery.csv) come from
  `python -m discovery.symbolic`. One row per system, initial regime and seed.
  The `aN` and `pN` columns give the excess dimension after N extra
  observations for active and passive acquisition. Zero means complete
  recovery. Empty means outside that task's budget. Early convergence is
  carried forward unchanged.
- [Trace archive](symbolic/trials.jsonl.gz) contains every initial row, every
  passive draw, each exact query and each active witness. All values use
  rational strings. The first-candidate holdout column counts failures on
  32 broad test transitions. The symbolic ground truth never uses those
  test points.
- [Exact traffic probabilities](symbolic/traffic-exact.csv) aggregate paths
  by row space with integer weights. Use `python -m discovery.traffic`.
- [Noise sensitivity](symbolic/noise.csv) reports all 1,280 fits across
  five noise levels. Use `python -m discovery.noise`.
- [Model runs](models/README.md) include the primary comparison and the
  exploratory menu diagnostic. Use `python -m discovery.archive`.
- [Excavation](terrain/README.md) tests a ledger law on independent
  height differences. [Orbits](ephemeris/README.md) checks the projected
  angular-momentum law on an external numerical source. Both replay offline.
- [Expanded dictionaries](expanded/README.md) classify 36 feature sets
  and all 64 states of the automata. Use `python -m discovery.expanded`.
