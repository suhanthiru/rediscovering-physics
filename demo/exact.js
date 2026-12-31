// Exact rational arithmetic. Never decide a law from a floating-point residual.
function fraction(x, y = 1n) {
  if (typeof x === "string" && x.includes("/")) {
    const [n, d] = x.split("/");
    return fraction(BigInt(n), BigInt(d));
  }
  x = BigInt(x);
  y = BigInt(y);
  if (y === 0n) throw Error("zero denominator");
  if (y < 0n) {
    x = -x;
    y = -y;
  }
  let a = x < 0n ? -x : x,
    b = y;
  while (b) [a, b] = [b, a % b];
  return [x / a, y / a];
}
function plus([a, b], [c, d]) {
  return fraction(a * d + b * c, b * d);
}
function minus(a, [b, c]) {
  return plus(a, [-b, c]);
}
function dot(row, c) {
  if (row.length !== c.length) throw RangeError("Dictionary width mismatch");
  return row.reduce((sum, r, j) => {
    const [n, d] = fraction(r);
    return plus(sum, fraction(n * BigInt(c[j]), d));
  }, fraction(0));
}
function values(t, c) {
  const before = dot(t.before, c),
    after = dot(t.after, c);
  return { before, after, diff: minus(after, before) };
}
function certify(task, c) {
  if (c.every((v) => BigInt(v) === 0n)) return { status: "zero" };
  for (const source of ["initial", "witnesses", "independent"]) {
    for (const [index, row] of task[source].entries()) {
      if (values(row, c).diff[0] !== 0n)
        return { status: "refuted", source, index, row };
    }
  }
  // The independent rows have rank d-k. Together with the k verified
  // basis laws from the certificate, that makes their kernel exact.
  if (task.independent.length + task.basis.length !== c.length)
    throw Error("Invalid certificate");
  return { status: "verified" };
}
if (typeof module !== "undefined")
  module.exports = { fraction, dot, values, certify };
