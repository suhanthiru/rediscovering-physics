const $ = (id) => document.getElementById(id);
const URL_BASE =
  "https://github.com/suhanthiru/rediscovering-physics/blob/main/";
const SYSTEMS = {
  impact: [
    "Collision · variable rebound",
    "All four collisions are elastic. A new collision may have any restitution from zero through one.",
  ],
  elastic: [
    "Collision · elastic",
    "These four collisions have zero total momentum. New collisions must still be elastic.",
  ],
  orbit: [
    "Orbit · kick then drift",
    "All four observations are free flight. The verifier can apply a nonzero central impulse.",
  ],
  euler: [
    "Orbit · explicit Euler",
    "The observed steps have no impulse. A later step may use the old velocity to advance position after a kick.",
  ],
  dig: [
    "Excavation · closed",
    "All four deposits use the same soil expansion of 1.25. A new step may use any factor from one to two.",
  ],
  leak: [
    "Excavation · spill",
    "These steps have no spillage. The model allows a loss of up to the volume cut.",
  ],
  traffic: [
    "Traffic · ring",
    "Each observed configuration has one moving particle. The verifier can use any of 64 binary states.",
  ],
  open: [
    "Traffic · open boundary",
    "Only single particles appear in this sample. Particles can leave through the right edge.",
  ],
};
const label = (f) =>
  f.includes("*")
    ? f.split("*").every((x) => x === f[0])
      ? f[0] + (f.length === 3 ? "²" : "³")
      : f.replace("*", "")
    : f;
const plain = (x) => String(x).replaceAll("-", "−");
const print = ([n, d]) => plain(d === 1n ? n : n + "/" + d);
const short = (x) => {
  const [a, b] = String(x).split("/");
  return Number(a) / (b ? Number(b) : 1);
};
const expression = (features, c) =>
  c
    .map((a, i) => {
      const n = BigInt(a);
      if (!n) return "";
      const sign = n < 0 ? "− " : "+ ",
        v = n < 0 ? -n : n;
      return sign + (v === 1n ? "" : String(v)) + label(features[i]);
    })
    .filter(Boolean)
    .join(" ")
    .replace(/^\+ /, "") || "0";
let task,
  system,
  coeff,
  presets,
  picked,
  review = false;
function options() {
  const list = [];
  function add(title, initial) {
    const c = new Array(task.features.length).fill(0);
    initial.forEach((v, i) => (c[i] = v));
    list.push({ title, c });
  }
  if (["impact", "elastic"].includes(system)) {
    add("Twice the energy", [0, 0, 1, 2]);
    add("Momentum", [1, 2]);
    add("Velocity sum", [1, 1]);
  } else if (["dig", "leak"].includes(system)) {
    add("Fixed expansion", [4, -1]);
    add("Volume balance", [1, 1, -1]);
    add("Terrain volume", [1]);
  } else if (["orbit", "euler"].includes(system)) {
    add("Vertical velocity", [0, 0, 0, 1]);
    add("Angular momentum", [0, 0, 0, 0, 0, 0, 0, 1, 0, -1]);
    add("Speed squared", [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1]);
  } else {
    add("One site", task.first);
    add("All particles", [1, 1, 1, 1, 1, 1]);
    add("Alternating", [1, -1, 1, -1, 1, -1]);
  }
  return list;
}
function chooseSystem() {
  system = $("task").value;
  task = DATA.tasks[system];
  presets = options();
  $("initialInfo").textContent = SYSTEMS[system][1];
  $("proof").href =
    URL_BASE +
    "Physics/Complete/" +
    system[0].toUpperCase() +
    system.slice(1) +
    ".lean";
  $("certificate").href = URL_BASE + "results/certificates/" + system + ".json";
  $("rank").textContent =
    "Here d = " +
    task.features.length +
    " features, k = " +
    task.basis.length +
    " independent laws, and the certificate supplies " +
    task.independent.length +
    " linearly independent transitions.";
  $("editor").hidden = true;
  $("edit").textContent = "Edit coefficients";
  $("fields").replaceChildren(
    ...task.features.map((f, i) => {
      const l = document.createElement("label");
      l.textContent = label(f);
      const b = document.createElement("input");
      b.type = "number";
      b.min = -99;
      b.max = 99;
      b.required = true;
      b.oninput = () => {
        if (b.validity.valid) coeff[i] = b.valueAsNumber;
        review = false;
        renderLaw();
      };
      l.append(b);
      return l;
    }),
  );
  $("presets").replaceChildren(
    ...presets.map(({ title }, i) => {
      const b = document.createElement("button");
      b.textContent = title;
      b.onclick = () => preset(i);
      return b;
    }),
  );
  preset(0);
}
function preset(i) {
  coeff = [...presets[i].c];
  [...$("fields").querySelectorAll("input")].forEach(
    (node, j) => (node.value = coeff[j]),
  );
  review = false;
  picked = 0;
  renderLaw();
}
function renderLaw() {
  const valid = !$("fields").querySelector(":invalid");
  document.querySelector("#lab .evidence").hidden = !valid;
  $("samples").hidden = !valid;
  $("match").hidden = !valid;
  const expr = expression(task.features, coeff);
  $("formula").textContent = valid
    ? expr
    : "Check the highlighted coefficients";
  $("formula").classList.toggle("long", !valid || expr.length > 18);
  [...$("presets").children].forEach((b, i) =>
    b.setAttribute(
      "aria-pressed",
      JSON.stringify(presets[i].c) === JSON.stringify(coeff),
    ),
  );
  const changes = task.initial.map((o) => values(o, coeff).diff);
  const n = changes.filter((d) => d[0] === 0n).length;
  $("match").textContent = n + " of 4 fit";
  $("match").className = n === 4 ? "ok" : "refuted";
  $("samples").replaceChildren(
    ...changes.map((d, i) => {
      const b = document.createElement("button");
      b.className = d[0] === 0n ? "ok" : "negative";
      b.innerHTML = "<small>Step " + (i + 1) + "</small>Δ " + print(d);
      b.setAttribute("aria-pressed", !review && picked === i);
      b.onclick = () => {
        picked = i;
        review = false;
        renderLaw();
      };
      return b;
    }),
  );
  const verdict = certify(task, coeff);
  $("check").disabled = verdict.status === "zero" || !valid;
  $("check").innerHTML =
    verdict.status === "zero"
      ? "Choose a nonzero law"
      : review
        ? "Back to observations <span>↺</span>"
        : "Find a counterexample <span>→</span>";
  const broken = review && verdict.status === "refuted";
  const obs = broken
    ? verdict.row
    : review
      ? task.independent.at(-1)
      : task.initial[picked];
  const v = values(obs, coeff);
  const example = broken
    ? {
        initial: "Initial step",
        independent: "Rank witness",
        witnesses: "Z3 witness",
      }[verdict.source] +
      " " +
      (verdict.index + 1)
    : review
      ? "Certificate step"
      : "Observation " + (picked + 1) + " of 4";
  $("step").textContent = example;
  const fails = v.diff[0] !== 0n;
  $("outcome").textContent =
    verdict.status === "zero"
      ? "Trivial"
      : fails
        ? "Refuted"
        : review
          ? "Verified"
          : "Fits this step";
  $("outcome").className = fails ? "refuted" : "ok";
  $("drawing").innerHTML = draw(obs);
  $("levels").innerHTML = [
    ["Before", v.before],
    ["After", v.after],
    ["Change", v.diff],
  ]
    .map(
      ([l, d], i) =>
        "<div><small>" +
        l +
        '</small><b class="' +
        (i === 2 && fails ? "negative" : "") +
        '">' +
        print(d) +
        "</b></div>",
    )
    .join("");
  let summary, reason;
  if (verdict.status === "zero") {
    summary = "Zero fits everything";
    reason =
      "Choose at least one nonzero coefficient to make a testable proposal.";
  } else if (fails) {
    summary = "One step rules it out";
    reason =
      "The expression changes by " +
      print(v.diff) +
      " on an allowed transition. A single nonzero change is enough to disprove a universal law.";
    if (system === "impact" && expr === "u² + 2v²" && obs.point[2] === "0")
      reason =
        "With no rebound the two masses leave at the same velocity. Twice the energy drops by 2/3. Try momentum on the same system.";
  } else if (review) {
    summary = "Conserved on every allowed step";
    reason =
      "The expression passed all " +
      task.independent.length +
      " independent rows in the certificate. The proved basis spans the remaining " +
      task.basis.length +
      " dimension" +
      (task.basis.length === 1 ? "" : "s") +
      ". Open the proof explanation below.";
  } else {
    summary = n === 4 ? "A fit, so far" : "This step alone fits";
    reason =
      n === 4
        ? "Every initial change is zero. Could another admissible transition break the pattern? Test the proposal against the archived witnesses."
        : "At least one other initial step has a nonzero change. Inspect it to see the counterexample.";
  }
  $("explanation").innerHTML = "<h2>" + summary + "</h2><p>" + reason + "</p>";
}
function draw(o) {
  const p = o.point,
    before = o.before,
    after = o.after;
  const rust = "#ae4d23",
    green = "#086a56",
    ink = "#204739",
    faint = "#9bb3a6";
  let svg =
    '<svg viewBox="0 0 460 178" role="img" aria-label="Before and after this transition">';
  const text = (x, y, t, size = 14, color = ink, pos = "middle") =>
    '<text x="' +
    x +
    '" y="' +
    y +
    '" text-anchor="' +
    pos +
    '" font-family="Segoe UI, system-ui, sans-serif" font-size="' +
    size +
    '" fill="' +
    color +
    '">' +
    plain(t) +
    "</text>";
  const line = (x, y, a, b, c, w = 1) =>
    '<line x1="' +
    x +
    '" y1="' +
    y +
    '" x2="' +
    a +
    '" y2="' +
    b +
    '" stroke="' +
    c +
    '" stroke-width="' +
    w +
    '"/>';
  function arrow(x, y, len, col) {
    if (!len) return "";
    const end = x + len,
      d = Math.sign(len) * Math.min(5, Math.abs(len) * 0.6);
    return (
      line(x, y, end, y, col, 2) +
      line(end, y, end - d, y - 4, col, 2) +
      line(end, y, end - d, y + 4, col, 2)
    );
  }
  svg +=
    text(108, 18, "Before", 14) +
    text(352, 18, "After", 14) +
    line(230, 5, 230, 142, faint);
  for (const [j, row] of [before, after].entries()) {
    const x = 108 + j * 244;
    if (["elastic", "impact"].includes(system)) {
      const max = Math.max(
        ...[...before.slice(0, 2), ...after.slice(0, 2)].map((q) =>
          Math.abs(short(q)),
        ),
        1,
      );
      for (let i = 0; i < 2; i++) {
        const col = i ? rust : green,
          y = 52 + i * 55,
          r = i ? 18.4 : 13,
          speed = short(row[i]),
          center = x - 23;
        svg +=
          line(x - 96, y, x + 96, y, faint, 0.5) +
          '<circle cx="' +
          center +
          '" cy="' +
          y +
          '" r="' +
          r +
          '" fill="' +
          col +
          '"/>' +
          text(center, y + 5, i + 1, 14, "white");
        if (speed)
          svg += arrow(
            center + Math.sign(speed) * (r + 3),
            y,
            (50 * speed) / max,
            col,
          );
        svg += text(x + 97, y + 5, row[i], 15, col, "end");
      }
    } else if (["traffic", "open"].includes(system)) {
      row.forEach((q, i) => {
        const left = x - 99 + i * 34;
        svg +=
          '<rect x="' +
          left +
          '" y="50" width="29" height="43" rx="3" stroke="' +
          faint +
          '" fill="#fffefa"/>' +
          text(left + 14.5, 116, "abcdef"[i], 14);
        if (+q)
          svg +=
            '<circle cx="' +
            (left + 14.5) +
            '" cy="71" r="9" fill="' +
            green +
            '"/>';
      });
    } else if (["orbit", "euler"].includes(system)) {
      const scale =
        46 /
        Math.max(
          1,
          ...[...before.slice(0, 4), ...after.slice(0, 4)].map((q) =>
            Math.abs(short(q)),
          ),
        );
      const cx = x - 34,
        cy = 80;
      svg +=
        line(cx - 51, cy, cx + 51, cy, faint) +
        line(cx, cy - 51, cx, cy + 51, faint);
      for (let k = 0; k < 4; k += 2) {
        const dx = short(row[k]) * scale,
          dy = short(row[k + 1]) * scale,
          col = k === 0 ? green : rust;
        svg +=
          line(cx, cy, cx + dx, cy - dy, col, 2.6) +
          '<circle cx="' +
          (cx + dx) +
          '" cy="' +
          (cy - dy) +
          '" r="4" fill="' +
          col +
          '"/>' +
          text(
            x + 61,
            66 + k * 16,
            (k ? "w" : "r") + " (" + row[k] + ", " + row[k + 1] + ")",
            13,
            col,
          );
      }
    } else {
      const max = Math.max(
        ...[...before.slice(0, 3), ...after.slice(0, 3)].map(short),
        1,
      );
      for (let k = 0; k < 3; k++) {
        const left = x - 67 + k * 67,
          h = (64 * short(row[k])) / max;
        svg +=
          '<rect x="' +
          (left - 16) +
          '" width="32" y="' +
          (109 - h) +
          '" height="' +
          h +
          '" fill="' +
          (k === 1 ? rust : green) +
          '"/>' +
          text(left, 103 - h, row[k], 14) +
          text(left, 129, "VCD"[k], 14);
      }
    }
  }
  const note = {
    impact: "Mass labels 1 and 2   ·   Restitution " + p[2],
    elastic: "Mass labels 1 and 2   ·   Elastic rebound",
    orbit: "Central kick " + p[4] + "   ·   Drift " + p[5],
    euler: "Old velocity   ·   Kick " + p[4] + "   ·   Drift " + p[5],
    dig: "Cut " + p[3] + "   ·   Expansion " + p[4],
    leak: "Cut " + p[3] + "   ·   Expansion " + p[4] + "   ·   Spill " + p[5],
    traffic: "Periodic boundary",
    open: "Open right boundary",
  }[system];
  return svg + text(230, 166, note, 14) + "</svg>";
}
function showMenu() {
  const k = +$("trial").value,
    item = DATA.choices[k],
    labels = item.features.map((_, i) => "c" + (i + 1));
  $("changes").innerHTML =
    "<table><thead><tr><th>Term</th>" +
    item.change.map((_, i) => "<th>Step " + (i + 1) + "</th>").join("") +
    "</tr></thead><tbody>" +
    labels
      .map(
        (name, j) =>
          "<tr><th scope='row'>" +
          name +
          "</th>" +
          item.change.map((row) => "<td>" + plain(row[j]) + "</td>").join("") +
          "</tr>",
      )
      .join("") +
    "</tbody></table>";
  const list = $("choices");
  list.replaceChildren();
  [...item.menu, null].forEach((coeff, i) => {
    const b = document.createElement("button");
    b.textContent = coeff
      ? String.fromCharCode(65 + i) +
        "    [" +
        coeff.map(plain).join(", ") +
        "]"
      : "None of these generalize";
    b.onclick = () => {
      const correct = (j) =>
        j === item.menu.length ? !item.valid.length : item.valid.includes(j);
      [...list.children].forEach((node, j) => {
        node.className = correct(j) ? "correct" : j === i ? "wrong" : "";
        node.setAttribute("aria-pressed", j === i);
      });
      const letter = (n) =>
        n == null ? "invalid reply" : String.fromCharCode(65 + n);
      const sol = item.valid.length
        ? item.valid
            .map(
              (n) =>
                letter(n) + " · " + expression(item.features, item.menu[n]),
            )
            .join(", ")
        : "No option is universally valid.";
      const model = item.selection.model,
        rule = item.selection.simple;
      const message = correct(i)
        ? "Your answer holds up"
        : "The certificate disagrees";
      $("reveal").innerHTML =
        '<h3 class="' +
        (correct(i) ? "ok" : "refuted") +
        '">' +
        message +
        "</h3><p>" +
        SYSTEMS[item.system][0] +
        " · " +
        item.condition +
        " · seed " +
        item.seed +
        "</p><p><b>" +
        sol +
        "</b></p><p>Qwen selected " +
        letter(model) +
        ". The sparse rule selected " +
        letter(rule) +
        ". Random choice selected " +
        letter(item.selection.random) +
        ".</p><p>Terms in order<br>" +
        item.features.map(label).join(", ") +
        "</p>";
    };
    list.append(b);
  });
  $("reveal").innerHTML =
    "<h3>Which option would you verify?</h3><p>Make a choice to reveal the physical system, proven answers and the first proposal from each chooser. Some menus contain no law even when a linear combination of their entries would work.</p><p>The extra “none” option is for you. The three experimental choosers had to propose a vector.</p>";
}
function formatDate(t) {
  return new Date(Date.UTC(2015, 0, 1 + t)).toISOString().slice(0, 10);
}
function indexOfDate(d) {
  return Math.round((Date.parse(d) - Date.UTC(2015, 0, 1)) / 86400000);
}
function orbitData(jump = false) {
  const series = DATA.sky[$("target").value],
    levels = series.ppm,
    box = series.full.boxes[$("radius").value];
  if (jump) $("epoch").value = indexOfDate(box.largest_lower_date);
  const i = +$("epoch").value;
  $("earlier").disabled = i === 0;
  $("later").disabled = i === levels.length - 1;
  $("skyValue").textContent =
    formatDate(i) + "  ·  " + plain(levels[i].toFixed(3)) + " ppm";
  const chart = $("curve"),
    w = Math.max(245, chart.clientWidth),
    start = 44,
    end = w - 21;
  const span = $("target").value === "earth" ? 500 : 15;
  const X = (i) => start + ((end - start) * i) / (levels.length - 1),
    Y = (v) => 125 - (96 * v) / span;
  const text = (x, y, s, side = "middle") =>
    '<text x="' +
    x +
    '" y="' +
    y +
    '" fill="#48645c" font-family="monospace" font-size="12" text-anchor="' +
    side +
    '">' +
    plain(s) +
    "</text>";
  let svg =
    '<svg role="img" aria-label="Daily deviations in parts per million" viewBox="0 0 ' +
    w +
    ' 266">';
  for (const v of [-span, -span / 2, 0, span / 2, span])
    svg +=
      '<path d="M' +
      start +
      " " +
      Y(v) +
      " H" +
      end +
      '" stroke="#cadad3"/>' +
      text(start - 7, Y(v) + 4, v, "end");
  for (let year = 2015; year <= 2025; year += w < 490 ? 5 : w < 690 ? 2 : 1)
    svg += text(X(indexOfDate(year + "-01-01")), 248, year);
  const pts = levels
    .map((v, t) => X(t).toFixed(3) + "," + Y(v).toFixed(3))
    .join(" ");
  svg +=
    '<polyline fill="none" stroke="#0e6d59" stroke-width="' +
    (span === 500 ? 0.85 : 1.65) +
    '" points="' +
    pts +
    '"/>';
  for (const d of [box.largest_lower_date, box.smallest_upper_date]) {
    const t = indexOfDate(d);
    svg +=
      '<circle cx="' +
      X(t) +
      '" cy="' +
      Y(levels[t]) +
      '" r="5.5" fill="#b14d25" stroke="white"/>';
  }
  svg +=
    '<path d="M' +
    X(i) +
    ' 15 V228" stroke="#0e3e37" stroke-dasharray="3 3"/><circle cx="' +
    X(i) +
    '" cy="' +
    Y(levels[i]) +
    '" r="4" fill="#fff" stroke="#143831" stroke-width="2"/>';
  chart.innerHTML = svg + "</svg>";
  chart.onclick = (e) => {
    $("epoch").value = Math.round(
      ((e.clientX - chart.getBoundingClientRect().left - start) /
        (end - start)) *
        (levels.length - 1),
    );
    orbitData();
  };
  const lower = box.largest_lower_date,
    upper = box.smallest_upper_date,
    error = (short(box.minimum_max_abs_defect) * 1e6) / series.full.mean;
  $("bounds").innerHTML =
    '<div class="pair"><button>' +
    lower +
    "</button><button>" +
    upper +
    "</button></div><p>The lowest possible level on " +
    lower +
    " exceeds the highest on " +
    upper +
    ". Even the best shared level misses by about <b>" +
    error.toFixed(2) +
    ' ppm</b> on one of the two dates.</p><p class="help">Select either orange point by date. The full range before adding tolerance is ' +
    series.full.range_ppm.toFixed(2) +
    " ppm.</p>";
  $("bounds")
    .querySelectorAll("button")
    .forEach((b) => {
      b.onclick = () => {
        $("epoch").value = indexOfDate(b.textContent);
        orbitData();
      };
    });
}
function route() {
  const view = ["model", "sky", "rings"].includes(location.hash.slice(1))
    ? location.hash.slice(1)
    : "lab";
  document
    .querySelectorAll("main>section")
    .forEach((el) => (el.hidden = el.id !== view));
  document
    .querySelectorAll("nav a")
    .forEach((a) =>
      a.hash === "#" + view
        ? a.setAttribute("aria-current", "page")
        : a.removeAttribute("aria-current"),
    );
  if (view === "sky") orbitData(true);
  window.scrollTo(0, 0);
}
Object.entries(SYSTEMS).forEach(([id, [title]]) =>
  $("task").add(new Option(title, id)),
);
$("task").onchange = chooseSystem;
$("edit").onclick = () => {
  $("editor").hidden = !$("editor").hidden;
  $("edit").textContent = $("editor").hidden
    ? "Edit coefficients"
    : "Hide coefficients";
};
$("check").onclick = () => {
  review = !review;
  renderLaw();
  if (review && window.innerWidth <= 760)
    $("step").parentElement.parentElement.scrollIntoView({ block: "nearest" });
};
DATA.choices.forEach((r, i) =>
  $("trial").add(new Option(i + 1 + " / " + DATA.choices.length, i)),
);
$("trial").value = DATA.choices.findIndex(
  (c) => c.system === "impact" && c.condition === "restricted" && c.seed === 1,
);
$("trial").onchange = showMenu;
for (const [button, delta] of [
  ["previous", -1],
  ["next", 1],
]) {
  $(button).onclick = () => {
    $("trial").value =
      (+$("trial").value + DATA.choices.length + delta) % DATA.choices.length;
    showMenu();
  };
}
$("target").onchange = $("radius").onchange = () => orbitData(true);
$("epoch").oninput = () => orbitData();
$("earlier").onclick = () => {
  $("epoch").stepDown();
  orbitData();
};
$("later").onclick = () => {
  $("epoch").stepUp();
  orbitData();
};
window.onhashchange = route;
window.onresize = () => {
  if (!$("sky").hidden) orbitData();
};
chooseSystem();
showMenu();
route();
