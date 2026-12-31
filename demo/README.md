# Experiment notebook

Download [the standalone HTML](https://github.com/suhanthiru/rediscovering-physics/raw/refs/heads/main/docs/index.html)
and open it locally. If GitHub shows the file as text, use its download
button. The page needs JavaScript and BigInt support. All experiments
work offline. Only the source links open external pages.

## Four things to try

**Test a law.** Try energy on a collision with variable restitution.
It agrees with all four elastic observations. Find the counterexample.
Repeat with momentum, and check what changes if collisions must be elastic.
Use the coefficient editor to test your own expressions. Integers from
−99 to 99 are supported. The zero vector is inadmissible.

The [browser calculation](exact.js) uses rational arithmetic on the
four observations, archived Z3 witnesses and independent rank rows.
The certification argument uses the complete dictionary classifications.
The browser never calls Z3 or Lean. The [build script](../discovery/demo.py)
checks each certificate before embedding the evidence.

**Model challenge.** Choose from the actual first menus in 120 trials.
Proposals are shuffled in the same order as the archived prompt. The
notebook transposes the change matrix for small screens. The extra option
to reject the whole menu is only for the human reader. Replay the
complete model trials offline with `python -m discovery.archive`.

**Orbit data.** Select the Earth center or Earth-Moon barycenter. Inspect
daily levels and jump to either date of the contradiction. The chart rounds
levels to six decimal places in ppm. [Exact endpoints](../results/ephemeris/summary.json)
and the [Lean statements](../Physics/Ephemeris.lean) use rational arithmetic.

**Traffic.** Advance two configurations by three steps. One repeats
while the other has moved halfway around the ring. Toggle any site or
switch to open boundaries. All states use the same [finite catalogue](../results/expanded/states.csv)
checked against Lean. See [the cubic classification](../results/expanded/README.md).

## Rebuild and test

```sh
python -m pip install -e ".[web]"
python -m discovery.demo
python -m discovery.demo --check
python -m playwright install chromium
python -m demo.smoke --preview
```

With a local browser, set CHROMIUM to its executable instead of installing
one. The smoke test compares 394 proposed vectors (including zero controls)
to the Python oracle, checks all presets, evaluates each archived first
menu and follows all four two-date witnesses. It checks offline loading
and layout widths. The optional preview refreshes the README figure.
