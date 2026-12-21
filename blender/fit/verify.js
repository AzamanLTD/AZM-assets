// Run with node verify.js. Test the geometry independently of the viewer.
const assert = require("node:assert/strict");
const { form, reference, types } = require("./form.js");
const topology = (parts) => parts.map((p) => [p.name, p.vertices.length, p.n]);
const expected = topology(form());
let checks = 0;
for (const type of types.keys()) {
  for (const m of [
    reference,
    { ...reference, arm: 42, shoulder: 30, upperArm: 20, thigh: 35 },
    { ...reference, arm: 78, shoulder: 60, upperArm: 57, thigh: 88 },
    {
      chest: 70,
      waist: 54,
      hips: 74,
      inseam: 58,
      left: 18,
      right: 20,
      width: 6,
    },
    {
      chest: 145,
      waist: 135,
      hips: 150,
      inseam: 98,
      left: 34,
      right: 32,
      width: 15,
    },
    { ...reference, hips: 130, waist: 65, inseam: 90 },
  ]) {
    const parts = form(m, type);
    assert.deepEqual(topology(parts), expected);
    assert(
      parts.every((p) => p.vertices.every((v) => v.every(Number.isFinite))),
    );
    const body = parts.find((p) => p.name === "Trunk");
    for (const [key, y] of Object.entries({ chest: 46, waist: 64, hips: 82 })) {
      const ring = body.vertices.filter((v) => v[1] === y);
      assert.equal(ring.length, body.n);
      let c = 0;
      ring.forEach(([x, , z], i) => {
        const b = ring[(i + 1) % ring.length];
        c += Math.hypot(x - b[0], z - b[2]);
      });
      assert(
        Math.abs(c - m[key]) < 0.01,
        key + " " + c + " expected " + m[key],
      );
    }
    for (const side of ["Left", "Right"]) {
      const foot = parts.filter(
        (p) => p.name === side + " foot" || p.name.startsWith(side + " toe "),
      );
      const z = foot.flatMap((p) => p.vertices.map((v) => v[2]));
      assert(
        Math.abs(Math.max(...z) - Math.min(...z) - m[side.toLowerCase()]) <
          0.01,
      );
    }
    const measures = { ...reference, ...m };
    function row(name, y) {
      const p = parts.find((v) => v.name === name),
        i = p.levels.indexOf(y) * p.n;
      return p.vertices.slice(i, i + p.n);
    }
    function centre(name, y) {
      return row(name, y).reduce(
        (a, v, _, r) => a.map((b, k) => b + v[k] / r.length),
        [0, 0, 0],
      );
    }
    function distance(a, b) {
      return Math.hypot(...a.map((x, i) => x - b[i]));
    }
    const [top, elbow, wrist] = [30, 61, 82].map((y) => centre("Left arm", y));
    assert(
      Math.abs(distance(top, elbow) + distance(elbow, wrist) - measures.arm) <
        0.01,
    );
    assert(
      Math.abs(distance(top, centre("Right arm", 30)) - measures.shoulder) <
        0.01,
    );
    for (const [name, y, k] of [
      ["Left arm", 48, "upperArm"],
      ["Right leg", 93, "thigh"],
    ]) {
      const length = row(name, y).reduce(
        (a, p, i, r) => a + distance(p, r[(i + 1) % r.length]),
        0,
      );
      assert(Math.abs(length - measures[k]) < 0.01);
    }
    checks++;
  }
}
console.log(checks + " geometry cases passed");
