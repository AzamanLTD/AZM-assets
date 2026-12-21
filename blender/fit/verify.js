// Run with node verify.js. Test the geometry independently of the viewer.
const assert = require("node:assert/strict");
const { form, reference, types } = require("./form.js");
const topology = (parts) => parts.map((p) => [p.name, p.vertices.length, p.n]);
const expected = topology(form());
let checks = 0;
for (const type of types.keys()) {
  for (const m of [
    reference,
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
    checks++;
  }
}
console.log(checks + " geometry cases passed");
