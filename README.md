# Rediscovering Physics

Could a few examples convince a model that velocity is conserved in orbit?
They could if every observation was a stretch of free flight.

This experiment gives a learner exact observations from four simulators.
A separate verifier can either refute a proposed conservation law with one
concrete transition or certify the identity for the specified step. The
central comparison is whether that refutation teaches the learner more
than another random observation.

The [prospective protocol](PROTOCOL.md) fixes the systems, baselines, outcomes
and budget before collecting model responses.

## Try one discovery

```sh
python -m pip install -e ".[test]"
python -m discovery impact
python -m discovery orbit --json
python -m pytest -q
```

The restricted impact sample contains only elastic collisions. A quadratic
quantity passes all four observations. Z3 can refute it using two incoming
velocities and a coefficient of restitution. The simulator replays that
point using center-of-mass coordinates. Adding its feature differences
leaves one independent invariant, total momentum.

Each refutation eliminates at least one dimension. When an entire null-space
basis verifies, linearity certifies every vector in its span. This guarantee
is relative to the supplied features and one-step model.

Read the [concrete systems](discovery/systems.py), the separate [SMT
encoding](discovery/verifier.py), or the [synthesis loop](discovery/search.py).
