"""Counterexample-guided synthesis of the entire invariant subspace."""

from .linear import Fit
from .verifier import check


def discover(system, examples):
    fit = Fit(system.width)
    for example in examples:
        fit.add(example.delta)
    trace = []
    proven = set()
    while True:
        for law in fit.basis():
            if law in proven:
                continue
            result = check(system, law)
            step = {"rank": fit.rank, "law": law, "status": result.status}
            trace.append(step)
            if result.status == "unknown":
                raise RuntimeError(result.reason)
            if result.status == "verified":
                proven.add(law)
                continue
            cex = result.witness
            step.update(witness=cex.record(), residual=str(cex.residual(law)))
            if not fit.add(cex.delta):
                raise AssertionError(
                    "a refuted null vector requires a new independent row"
                )
            break
        else:
            return fit.basis(), trace
