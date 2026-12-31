"""Check the offline notebook, including an independent Z3 verdict for each test vector."""

from __future__ import annotations

import argparse
import os
import re
from random import Random

from playwright.sync_api import expect, sync_playwright

from discovery.demo import OUT, tasks
from discovery.systems import SYSTEMS
from discovery.verifier import check


def proposals():
    rng = Random(193)
    rows = []
    for name, case in tasks().items():
        s = SYSTEMS[name]
        vectors = [*case["basis"], [0] * s.width]
        vectors.extend([[int(i == j) for i in range(s.width)] for j in range(s.width)])
        vectors.extend(
            [[rng.randint(-99, 99) for _ in range(s.width)] for j in range(32)]
        )
        for _ in range(12):
            if not case["basis"]:
                break
            c = [0] * s.width
            for law in case["basis"]:
                a = rng.randint(-40, 40)
                c = [b + a * t for b, t in zip(c, law, strict=True)]
            vectors.append(c)
        for c in vectors:
            outcome = check(s, c).status if any(c) else "zero"
            if outcome == "unknown":
                raise AssertionError((name, c))
            rows.append([name, c, outcome])
    return rows


def smoke(preview):
    errors, requests = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True, executable_path=os.environ.get("CHROMIUM")
        )
        page = browser.new_page(viewport={"width": 1300, "height": 940})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url))
        page.goto(OUT.as_uri())
        element = page.locator
        expect(element("#formula")).to_have_text("u² + 2v²")
        element("#check").click()
        expect(element("#outcome")).to_have_text("Refuted")
        expect(element("#levels")).to_contain_text("−2/3")
        if preview:
            element("#lab .labgrid").screenshot(path=OUT.with_name("experiment.png"))
        element("#presets button").nth(1).click()
        element("#check").click()
        expect(element("#outcome")).to_have_text("Verified")
        element("#edit").click()
        fields = element("#fields input")
        for field in fields.all():
            field.fill("0")
        expect(element("#check")).to_be_disabled()
        fields.first.fill("120")
        expect(element("#lab .evidence")).to_be_hidden()
        fields.first.fill("1")
        expect(element("#check")).to_be_enabled()
        cases = proposals()
        errors.extend(
            page.evaluate(
                """items=>items.filter(([s,c,status])=>certify(DATA.tasks[s],c).status!==status)""",
                cases,
            )
        )
        for s in SYSTEMS:
            element("#task").select_option(s)
            for i in range(3):
                element("#presets button").nth(i).click()
                element("#check").click()
                expect(element("#outcome")).to_have_text(
                    re.compile("^(Verified|Refuted)$")
                )
        element('nav a[href="#model"]').click()
        expect(element("#model")).to_be_visible()
        element("#choices button").first.click()
        expect(element("#reveal")).to_contain_text("Qwen selected B")
        expect(element("#reveal")).to_contain_text("Your answer holds up")
        assert page.evaluate("""() => DATA.choices.every((m,i)=>{
          $('trial').value=i;showMenu();
          const j=m.valid.length?m.valid[0]:m.menu.length;
          $('choices').children[j].click();
          return $('reveal').textContent.includes('Your answer holds up') &&
            m.menu.every((c,k)=>m.change.every(row=>dot(row,c)[0]===0n) &&
              m.valid.includes(k) === (certify(DATA.tasks[m.system],
                DATA.tasks[m.system].features.map(f=>c[m.features.indexOf(f)])).status==='verified'));
        })""")
        element('nav a[href="#sky"]').click()
        expect(element("#sky")).to_be_visible()
        for target in ("emb", "earth"):
            element("#target").select_option(target)
            for e in ("1e-7", "1e-12"):
                element("#radius").select_option(e)
                for button in (".pair button:first-child", ".pair button:last-child"):
                    element(button).click()
                    expect(element("#skyValue")).to_contain_text(
                        element(button).inner_text()
                    )
        element("#epoch").press("End")
        expect(element("#skyValue")).to_contain_text("2025-01-01")
        element('nav a[href="#rings"]').click()
        expect(element("#rings")).to_be_visible()
        expect(element("#leftRoad")).to_contain_text("Period 3")
        expect(element("#rightRoad")).to_contain_text("Period 6")
        for _ in range(3):
            element("#stepRoad").click()
        expect(element("#leftRoad .wheel span")).to_have_text("100100")
        expect(element("#rightRoad .wheel span")).not_to_have_text("101000")
        element("#startOver").click()
        element("#leftRoad button").first.click()
        expect(element("#invariant")).to_contain_text("already distinguishes")
        element("#edge").select_option("open_next")
        element("#ticks").press("End")
        expect(element("#leftRoad .wheel span")).to_have_text("000000")
        expect(element("#rightRoad .wheel span")).to_have_text("000000")
        assert page.evaluate("""() => DATA.states.every(r=>{
          const x = [...r.state].map(Number);
          const f = ring => x.map((v,i)=>v ?
            (i<5?x[i+1]:ring?x[0]:0) : (i>0?x[i-1]:ring?x[5]:0)).join("");
          return r.ring_next===f(true) && r.open_next===f(false);
        })""")
        for w in [360, 820, 1300]:
            page.set_viewport_size({"width": w, "height": 800})
            for route in ["lab", "model", "sky", "rings"]:
                element(f'nav a[href="#{route}"]').click()
                expect(element("#" + route)).to_be_visible()
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                )
        assert not errors, errors
        assert all(r.startswith("file:") for r in requests), requests
        browser.close()
        print(
            f"{len(cases)} coefficient tests, 24 presets, 120 menus, four orbital pairs and 64 traffic states passed."
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preview", action="store_true")
    smoke(cli.parse_args().preview)
