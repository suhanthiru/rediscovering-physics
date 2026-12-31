"""Each figure uses archived measurements or an exact worked example."""

import csv
import json
from fractions import Fraction
from statistics import mean

from discovery.ephemeris import load
from discovery.systems import SYSTEMS

from .layout import BLUE, BODY, INK, MIST, MUTED, ORANGE, ROOT, RULE, TEAL, W, X

RESULTS = ROOT / "results"


def table(path):
    with (RESULTS / path).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def data(path):
    return json.loads((RESULTS / path).read_text(encoding="utf8"))


def collision(p):
    state = SYSTEMS["impact"].observation([0, -1, 0])
    assert state.after[:2] == (Fraction(-2, 3), Fraction(-2, 3))
    y = p.y
    p.rect(X, y, W, 126, MIST)
    p.text(X + 13, y + 18, "ONE COUNTEREXAMPLE", "b", 8, TEAL)
    p.text(X + W - 13, y + 18, "Restitution e = 0", "s", 8.6, MUTED, "right")
    p.line(X + W / 2, y + 29, X + W / 2, y + 114, RULE)
    for i, lab in enumerate(["Incoming", "Outgoing"]):
        x = X + i * W / 2 + 15
        p.text(x, y + 40, lab, "b", 10, INK)
        # Mass is proportional to disk area. Arrow length encodes speed.
        for dx, rad, num, col, v in ((70, 10, 1, TEAL, 0), (182, 14.14, 2, BLUE, -1)):
            mid = x + dx - (i * 26 if num == 2 else 0)
            p.dot(mid, y + 66, rad, col)
            p.text(mid, y + 69, num, "b", 8.5, "#ffffff", "center")
            speed = v if i == 0 else -2 / 3
            if speed:
                tail = mid - rad - 3
                end = tail + 50 * speed
                p.line(tail, y + 66, end, y + 66, col, 1.7)
                p.plot([(end + 4, y + 62), (end, y + 66), (end + 4, y + 70)], col, 1.7)
            p.text(
                mid,
                y + 93,
                ("0" if v == 0 else "−1") if i == 0 else "−2/3",
                "s",
                9,
                BODY,
                "center",
            )
        p.text(
            x, y + 113, "P = −2     2K = " + ("2" if i == 0 else "4/3"), "b", 9.6, INK
        )
    p.y += 135


def traffic(p):
    rows = table("symbolic/traffic-exact.csv")
    runs = table("symbolic/recovery.csv")
    y = p.y
    for i, (txt, col, dash) in enumerate(
        [("Counterexamples", TEAL, False), ("Random draws", ORANGE, True)]
    ):
        x = X + i * 149
        p.plot([(x, y + 6), (x + 20, y + 6)], col, 1.7, dash)
        p.text(x + 25, y + 9, txt, "b", 8.6, col)
    p.dot(X + 295, y + 6, 2.5, "#ffffff", MUTED)
    p.text(X + 302, y + 9, "Observed in 32 trials per condition", "s", 8.4, MUTED)
    for i, (s, system) in enumerate([("traffic", "Ring"), ("open", "Open boundary")]):
        for j, (reg, short) in enumerate(
            [("restricted", "one initial particle"), ("broad", "broad initial states")]
        ):
            q = [v for v in rows if v["system"] == s and v["condition"] == reg]
            obs = [v for v in runs if v["system"] == s and v["condition"] == reg]
            assert len(q) == 7 and len(obs) == 32
            x0 = X + 26 + j * 265
            top = y + 43 + i * 142
            p.text(x0, top - 9, f"{system}  /  {short}", "b", 8.7, INK)
            for level in [0, 0.5, 1]:
                ty = top + 89 * (1 - level)
                p.line(x0, ty, x0 + 220, ty, RULE, 0.45)
                p.text(
                    x0 - 6, ty + 2.8, f"{int(level * 100)}", "s", 7.3, MUTED, "right"
                )
            for t in range(7):
                p.text(x0 + t * 220 / 6, top + 103, t, "s", 7.8, MUTED, "center")
            for name, col, dash in [("passive", ORANGE, True), ("active", TEAL, False)]:
                pts = [
                    (x0 + t * 220 / 6, top + 89 * (1 - float(row[name])))
                    for t, row in enumerate(q)
                ]
                p.plot(pts, col, 1.5, dash)
                for t, (x, _) in enumerate(pts):
                    frac = mean(r[f"{name[0]}{t}"] == "0" for r in obs)
                    p.dot(x, top + 89 * (1 - frac), 2.55, "#ffffff", col)
    p.text(
        X + W / 2,
        y + 306,
        "Additional observations after the first four",
        "b",
        8.6,
        MUTED,
        "center",
    )
    p.y += 316


def orbital(p):
    y = p.y
    for j, (target, lab, bounds) in enumerate(
        [
            ("earth", "Earth center", [-500, 0, 500]),
            ("emb", "Earth-Moon barycenter", [-15, 0, 15]),
        ]
    ):
        rows = load(target)
        levels = [r.level for r in rows]
        avg = mean(levels)
        ppm = [float((a - avg) * 10**6 / avg) for a in levels]
        assert min(ppm) >= bounds[0] and max(ppm) <= bounds[-1]
        x = X + 32
        top = y + 25 + j * 101
        length = W - 44
        p.text(x, top - 9, lab + "  ·  ppm", "b", 8.5, INK)
        for value in bounds:
            h = top + 33 - 33 * value / bounds[-1]
            p.line(x, h, x + length, h, RULE, 0.5)
            p.text(
                x - 7, h + 2.7, str(value).replace("-", "−"), "s", 7.8, MUTED, "right"
            )
        pts = []
        for i, val in enumerate(ppm):
            x1 = x + length * i / (len(rows) - 1)
            pts.append((x1, top + 33 - 33 * val / bounds[-1]))
            if rows[i].date.endswith("-01-01"):
                if rows[i].date.startswith("2020"):
                    p.plot([(x1, top - 4), (x1, top + 69)], MUTED, 0.65, True)
                if j == 1:
                    p.text(x1, top + 79, rows[i].date[:4], "s", 7.3, MUTED, "center")
        p.plot(pts, ORANGE if not j else TEAL, 0.48 if not j else 0.85)
    p.y += 216


def gains(p):
    y = p.y
    records = data("models/summary.json")["selection"]["arms"]
    p.text(X, y + 9, "Trials solved by proposal", "b", 9, INK)
    for i, key in enumerate(("simple", "model", "random")):
        x = X + 157 + i * 122
        lab = ["Sparse rule", "Qwen 7B", "Random"][i]
        shade = [TEAL, BLUE, ORANGE][i]
        p.text(x, y + 9, lab, "b", 8.6, shade)
        for j, n in enumerate(records[key]["solved_by_turn"]):
            p.rect(x, y + 21 + j * 17, 91, 8, MIST)
            p.rect(x, y + 21 + j * 17, n / 120 * 91, 8, shade)
            p.text(x + 97, y + 28 + j * 17, n, "b", 8.3, shade)
            if not i:
                p.text(X, y + 28 + j * 17, f"By turn {j + 1}", "s", 8.7, BODY)
    p.y += 93
