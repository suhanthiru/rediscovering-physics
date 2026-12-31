# Model comparison settings

The [protocol](PROTOCOL.md) sets the primary outcomes. These additional
implementation decisions were written before collecting trial outputs.

Only shuffled feature differences, expressed as exact rational numbers,
reach the model. The same shuffle is used for every turn, arm and model
in each system/condition/seed group. Both models receive an identical
instruction. Output is a JSON vector of integers from −3 to 3, with the
correct width requested via the [Ollama response format](https://docs.ollama.com/api/generate).
An independent parser checks width, primitive orientation and nontriviality.
The search spaces contain a basis of true laws for every positive task.

All arms share the first answer. Each later call is a fresh prompt with the
same generation seed across arms at a given turn. Fixed gets the original
rows, passive gets one additional broad draw, and counterexample gets one
additional refuting row. If a malformed, zero or unknown proposal produces no
witness, the counterexample arm gets the same passive draw for that turn.
A repeated witness stays in the transcript. No arm receives a previous
guess, task label, explanation or simulator source. The feedback here is the
row itself. A correct answer stops that arm. An incorrect answer costs one
turn even when it violates an already visible row.

Use the paired groups, not individual guesses, as the unit of analysis.
Shared data and schedules across models induce dependence. In addition to
per-model estimates, aggregate uncertainty by resampling entire seed blocks,
keeping all systems, conditions and models together. There are only twelve
such blocks. The comparisons describe this fixed suite.

Run with existing local weights and a running Ollama service. The collector
uses loopback only and never downloads a model. Replay requires neither
weights nor the service.

```sh
python -m discovery.collect
```

Collection is sequential to stay inside the memory of one consumer GPU.
Each completed group is saved atomically and can be skipped after interruption.
The full request builder and decoding settings are in [agents.py](discovery/agents.py).
Hardware and server versions may change stochastic output despite matching seeds.
