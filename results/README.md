# Evidence map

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
