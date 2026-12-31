# What can a counterexample teach?

[Read the 11-page report](Rediscovering-Physics.pdf) ·
[Original design](../PROTOCOL.md) · [Evidence map](../results/README.md)

The paper starts from a collision in which two velocities become one.
The first four transitions made the wrong law fit. The worked example,
rank bound, exact sampling probabilities, negative model result and two
transfer studies are all inspectable from the project root.

```sh
python -m pip install -e ".[test,report]"
python -m paper.check       # compare a temporary rebuild to the committed PDF
python -m paper.build       # replace the PDF after editing its source
```

The source uses the font files bundled with the pinned Matplotlib version.
ReportLab produces vector charts, selectable text, bookmarks and direct
links to evidence. The build reads local archives and requires no web
service. The comparison checks page text, drawing commands and link
destinations independently of PDF compression and container metadata.

## Reading guide

| Pages | Question |
|---|---|
| 1–2 | Which statements count as conservation laws? |
| 3–4 | How many independent observations are needed? See the [Lean proof](../Physics/Progress.lean) and [worked collision](../Physics/Worked.lean). |
| 5 | Did the model benefit from a counterexample or an algebra tool? |
| 6–7 | What happens with noise, grid simulation and a JPL ephemeris? |
| 8–9 | What supports the claims and what is left open? |
| 10–11 | What did the small dictionaries miss, and how do we prove it? |

The study is a technical project, without peer review or a claim of
algorithmic priority. OpenAI Codex assisted with code, proofs,
experiments, analysis and writing.
