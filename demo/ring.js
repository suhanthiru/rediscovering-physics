// Finite transitions and labels come from the archived six-cell catalogue.
const roads = [$("leftRoad"), $("rightRoad")];
let initialRoads = [36, 40];
let current = [36, 40];
function roadStart() {
  initialRoads = [36, 40];
  $("ticks").value = 0;
  roadDraw();
}
function roadDraw() {
  const tick = +$("ticks").value,
    edge = $("edge").value,
    open = edge === "open_next";
  $("tickCount").textContent = tick;
  $("stepRoad").disabled = tick === 12;
  $("stepBack").disabled = tick === 0;
  current = [...initialRoads];
  for (let i = 0; i < tick; i++)
    current = current.map((n) => parseInt(DATA.states[n][edge], 2));
  const pair = current.map((n) => DATA.states[n]);
  roads.forEach((el, j) => {
    const r = pair[j],
      first = DATA.states[initialRoads[j]];
    const slots = [...r.state]
      .map((bit, i) => {
        const theta = (i * Math.PI) / 3;
        const x = 50 + 37 * Math.sin(theta),
          y = 50 - 37 * Math.cos(theta);
        return (
          '<button data-cell="' +
          i +
          '" aria-pressed="' +
          (bit === "1") +
          '" aria-label="Road ' +
          (j + 1) +
          ", site " +
          "abcdef"[i] +
          '" style="left:' +
          x +
          "%;top:" +
          y +
          '%">' +
          "abcdef"[i] +
          "</button>"
        );
      })
      .join("");
    const clock = open
      ? '<path d="M100 26 A74 74 0 1 1 36 63"/>'
      : '<circle cx="100" cy="100" r="74"/>';
    const icon =
      '<svg aria-hidden="true" viewBox="0 0 200 200" fill="none" stroke="#879c93" stroke-width="2">' +
      clock +
      '<path d="M166 97l7 8 8-8"/>' +
      (open ? '<path d="M36 64L15 30m-1 10 1-10 10 3"/>' : "") +
      "</svg>";
    const label = open
      ? r.drain_steps + " steps to empty"
      : "Period " + r.period + " on cycle";
    el.innerHTML =
      '<div class="wheel">' +
      icon +
      "<span>" +
      r.state +
      "</span>" +
      slots +
      '</div><div class="roadInfo"><div class="meta">Road ' +
      (j ? "B" : "A") +
      "</div><h2>N = " +
      r.N +
      " &nbsp; J = " +
      r.J +
      "</h2><p>" +
      label +
      "</p><small>Started at " +
      first.state +
      "</small></div>";
    el.querySelectorAll("button").forEach(
      (b) =>
        (b.onclick = () => {
          initialRoads = [...current];
          initialRoads[j] ^= 1 << (5 - Number(b.dataset.cell));
          $("ticks").value = 0;
          roadDraw();
          el.querySelector('[data-cell="' + b.dataset.cell + '"]').focus({
            preventScroll: true,
          });
        }),
    );
  });
  const [a, b] = pair;
  let title, info;
  if (open) {
    title = "Only constants survive";
    info =
      "With no incoming cars, both configurations eventually reach the empty road. The worst case is eleven ticks from a full road.";
  } else if (a.N !== b.N) {
    title = "Particle count already distinguishes these states";
    info =
      "The conserved linear sum N differs. Try matching the two counts while changing the spacing.";
  } else if (a.J !== b.J) {
    title = "A cubic sees what count misses";
    info =
      "Both roads have " +
      a.N +
      " cars. Their different J values keep them in different components. The two trajectories can never meet.";
  } else {
    title = "Every invariant agrees on this pair";
    info =
      "Both trajectories reach " +
      a.representative +
      ". They can do so on different ticks. Any conserved quantity must give that state the same value on both paths.";
  }
  $("invariant").innerHTML = "<h2>" + title + "</h2><p>" + info + "</p>";
}
$("ticks").oninput = roadDraw;
$("edge").onchange = () => {
  $("ticks").value = 0;
  roadDraw();
};
$("stepBack").onclick = () => {
  $("ticks").stepDown();
  roadDraw();
};
$("stepRoad").onclick = () => {
  $("ticks").stepUp();
  roadDraw();
};
$("startOver").onclick = roadStart;
roadStart();
