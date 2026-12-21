// The model uses centimetres. Y points down, Z towards the viewer.
// Rings are interpolated as a surface, keeping vertex order fixed for shape keys.
const reference = {
  chest: 94,
  shoulder: 38,
  arm: 56,
  upperArm: 32,
  thigh: 56,
  waist: 76,
  hips: 100,
  inseam: 78,
  left: 25,
  right: 25,
  width: 9.6,
};
const types = ["Balanced", "Broad", "Curved", "Full"];
function form(m = reference, type = 0) {
  m = { ...reference, ...m };
  const pieces = [],
    N = 40,
    pi = Math.PI;
  const [shoulder, depth, bust, mass] = [
    [1, 1, 0.6, 1],
    [1.16, 1.05, 0.08, 1.12],
    [0.95, 0.96, 1.35, 1.01],
    [1.06, 1.12, 1.05, 1.24],
  ][type];
  // Elliptic sections preserve the chosen perimeter even when depth varies.
  function radius(c, r) {
    const h = ((1 - r) / (1 + r)) ** 2;
    return c / (pi * (1 + r) * (1 + (3 * h) / (10 + Math.sqrt(4 - 3 * h))));
  }
  const C = radius(m.chest, 0.74 * depth),
    W = radius(m.waist, 0.78 * depth),
    H = radius(m.hips, 0.72 * depth);
  const S = m.shoulder / 2 - 1.2,
    L = 90 + m.inseam;
  const leg = Math.max(5.5, H * 0.46),
    A = Math.max(S + 6, W + 7, H + 7);
  function part(name, rows, opts = {}) {
    let rings = [];
    for (let i = 0; i < rows.length - 1; i++) {
      for (let j = 0; j < 4; j++) {
        let t = j / 4;
        rings.push(
          rows[i].map((b, k) => {
            let a = rows[Math.max(0, i - 1)][k],
              c = rows[i + 1][k],
              d = rows[Math.min(rows.length - 1, i + 2)][k];
            return (
              b +
              0.5 *
                t *
                (c -
                  a +
                  t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
            );
          }),
        );
      }
    }
    rings.push(rows.at(-1));
    let vertices = [];
    for (const [y, x, z, rx, rz] of rings) {
      for (let i = 0; i < N; i++) {
        const angle = (2 * pi * i) / N,
          u = Math.sin(angle),
          v = Math.cos(angle);
        let X = x + rx * u,
          Y = y,
          Z = z + rz * v;
        if (opts.torso) {
          // Sculpt the rib cage and the front of the pelvis.
          const xAbs = Math.abs(u);
          const bulge = (a, b, c, d) =>
            Math.exp(-((y - a) ** 2) / b - (xAbs - c) ** 2 / d);
          if (v > 0) {
            Z += (1 + bust * 2.15) * bulge(45, 38, 0.48, 0.104) * v;
            Z +=
              0.8 * bulge(39, 34, 0.46, 0.21) * v -
              0.52 * bulge(39, 40, 0, 0.006);
            Z +=
              0.66 * bulge(57, 34, 0.55, 0.073) +
              0.44 * bulge(72, 36, 0.14, 0.22);
            Z -=
              0.34 * bulge(62, 200, 0, 0.003) +
              0.42 * bulge(67, 1, 0.01, 0.005);
          } else {
            Z -=
              1.2 * bulge(37, 85, 0.6, 0.085) +
              1.15 * bulge(81, 41, 0.43, 0.092);
          }
          Z -= 0.55 * Math.exp((-u * u) / 0.016) * Math.max(0, -v);
        }
        if (opts.foot) {
          Y = z + rz * v;
          Z = y;
        }
        const sign = Math.sign(x);
        if (name.endsWith("leg")) {
          const k = 90 + m.inseam * 0.48;
          const bump = (a, b, c, d) =>
            Math.exp(-((y - a) ** 2) / b - (u * sign - c) ** 2 / d);
          Z +=
            Math.max(0, v) *
            (1.25 * bump(k, 8, 0, 0.36) +
              1.1 * bump(k - 7, 24, -0.48, 0.13) +
              0.9 * bump(101, 120, 0.27, 0.21));
          X +=
            sign *
            (0.64 * bump(k + 12, 45, -0.68, 0.33) +
              0.55 * bump(k, 14, 0.84, 0.21));
        }
        if (name.endsWith("arm")) {
          Z +=
            v *
            (0.79 * Math.exp(-((y - 48) ** 2) / 32) +
              0.52 * Math.exp(-((y - 66) ** 2) / 28));
          X +=
            sign *
            0.65 *
            Math.exp(-((y - 36) ** 2) / 22) *
            Math.min(1, Math.max(0, (y - 30) / 5));
        }
        if (/palm|finger|thumb/.test(name)) {
          const angle = sign * 0.56,
            ox = x,
            oz = 2;
          X = ox + (X - ox) * Math.cos(angle) - (Z - oz) * Math.sin(angle);
          Z = oz + rx * u * Math.sin(angle) + (Z - oz) * Math.cos(angle);
        }
        vertices.push([X, Y, Z]);
      }
    }
    // Correct each tape loop and blend the correction into adjacent sections.
    if (opts.torso) {
      for (const [target, cm] of [
        [46, m.chest],
        [64, m.waist],
        [82, m.hips],
      ]) {
        const j = rings.findIndex((row) => row[0] === target);
        let length = 0;
        for (let i = 0; i < N; i++) {
          const a = vertices[j * N + i],
            b = vertices[j * N + ((i + 1) % N)];
          length += Math.hypot(a[0] - b[0], a[2] - b[2]);
        }
        for (const v of vertices) {
          const dy = Math.abs(v[1] - target);
          if (dy < 9) {
            const scale =
              1 + (cm / length - 1) * (0.5 + 0.5 * Math.cos((pi * dy) / 9));
            v[0] *= scale;
            v[2] *= scale;
          }
        }
      }
    }
    const arm = name.endsWith(" arm"),
      legPart = name.endsWith(" leg");
    if (arm || legPart) {
      const y = arm ? 48 : 93;
      const i = rings.findIndex((row) => row[0] === y) * N;
      const perimeter = vertices.slice(i, i + N).reduce((sum, v, j) => {
        const b = vertices[i + ((j + 1) % N)];
        return sum + Math.hypot(b[0] - v[0], b[2] - v[2]);
      }, 0);
      const ratio = (arm ? m.upperArm : m.thigh) / perimeter;
      for (let j = 0; j < rings.length; j++) {
        const [h, x, z] = rings[j],
          delta = Math.abs(h - y);
        const blend = Math.max(0, 1 - delta / (arm ? 14 : 19));
        const scale = 1 + (ratio - 1) * blend * blend * (3 - 2 * blend);
        for (let k = 0; k < N; k++) {
          const v = vertices[j * N + k];
          v[0] = x + (v[0] - x) * scale;
          v[2] = z + (v[2] - z) * scale;
        }
      }
    }
    if (/ arm$| palm$| finger | thumb$/.test(name)) {
      // Measure two segments through the elbow. Keep the hand its own length.
      const upper = Math.hypot(A + 0.5 - m.shoulder / 2, 0);
      const lower = Math.hypot(2.5, 3);
      const elbow = 30 + Math.sqrt((m.arm * 0.56) ** 2 - upper ** 2);
      const wrist = elbow + Math.sqrt((m.arm * 0.44) ** 2 - lower ** 2);
      const height = (y) =>
        y <= 30
          ? y
          : y <= 61
            ? 30 + ((y - 30) * (elbow - 30)) / 31
            : y <= 82
              ? elbow + ((y - 61) * (wrist - elbow)) / 21
              : y + wrist - 82;
      for (const v of vertices) v[1] = height(v[1]);
    }
    pieces.push({ name, n: N, vertices, levels: rings.map((row) => row[0]) });
  }
  part("Head", [
    [0, 0, -1, 0.1, 0.1],
    [1, 0, -1, 4, 5],
    [4, 0, -0.7, 7, 8],
    [9, 0, 0, 8, 9.5],
    [13, 0, 0.6, 7.5, 9],
    [17, 0, 1.7, 6.3, 7.8],
    [19.4, 0, 2.8, 5.8, 6.3],
    [21.7, 0, 5.6, 3.1, 3.4],
    [22.4, 0, 6, 0.15, 0.15],
  ]);
  part("Neck", [
    [14, 0, -1, 5, 5],
    [22, 0, -0.5, 5.1, 5.7],
    [26, 0, -1, 5.6, 6.4],
    [32, 0, -1, 10, 8],
  ]);
  part(
    "Trunk",
    [
      [24, 0, -1, 5, 5],
      [26.5, 0, -1, S * 0.53, 6.8],
      [29, 0, -1, S * 0.91, 8.8],
      [33, 0, -1, S + 1.2, 10.4],
      [40, 0, 0, C * 0.96, C * 0.67 * depth],
      [46, 0, 0, C, C * 0.74 * depth],
      [50, 0, -0.3, C * 0.95, C * 0.68 * depth],
      [55, 0, -0.2, C * 0.67 + W * 0.29, C * 0.49 + W * 0.19],
      [60, 0, 0, C * 0.23 + W * 0.76, C * 0.16 + W * 0.61],
      [64, 0, 0, W, W * 0.78 * depth],
      [68, 0, 0.2, W * 0.82 + H * 0.19, W * 0.65 + H * 0.15],
      [74, 0, -0.35, W * 0.21 + H * 0.75, W * 0.18 + H * 0.54 * depth],
      [78, 0, -0.7, H * 0.97, H * 0.7 * depth],
      [82, 0, -1, H, H * 0.72 * depth],
      [86, 0, -0.8, H * 0.88, H * 0.59 * depth],
      [89, 0, 0, H * 0.47, 6.8],
      [92, 0, 0, 2, 2],
    ],
    { torso: true },
  );
  for (const s of [-1, 1]) {
    const side = s > 0 ? "Left" : "Right",
      b = mass * (0.7 + (0.3 * C) / 17);
    function limb(name, rows, options) {
      part(
        side + " " + name,
        rows.map(([y, x, ...rest]) => [y, s * x, ...rest]),
        options,
      );
    }
    const a = S + 1.3;
    limb("arm", [
      [28.4, a - 1, -1, 1, 1],
      [30, a - 0.1, -1, 4 * b, 4.5 * b],
      [34, a + 0.45, -1, 5.5 * b, 6.1 * b],
      [38, a + (A - a) * 0.23, -0.4, 5.35 * b, 6 * b],
      [43, a + (A - a) * 0.39, 0, 4.85 * b, 5 * b],
      [48, a + (A - a) * 0.59, 0, 4.75 * b, 5.2 * b],
      [58, A, -1, 3.6 * b, 4.1 * b],
      [61, A + 0.5, -1, 3.45 * b, 3.8 * b],
      [66, A + 1, 0, 4 * b, 4.4 * b],
      [73, A + 2, 1, 3.2 * b, 3.6 * b],
      [82, A + 3, 2, 2.25 * b, 2.6 * b],
      [85, A + 3, 2, 2.2 * b, 2.6 * b],
    ]);
    limb("palm", [
      [82, A + 3, 2, 1.9, 2.4],
      [87, A + 3, 2, 2, 3.9],
      [91, A + 2.6, 2, 1.8, 3.6],
      [93, A + 2.5, 2, 1.5, 3],
    ]);
    for (let f = 0; f < 4; f++) {
      const z = 4.7 - f * 1.75,
        end = 99 + [0, 1, 0, -2][f];
      limb("finger " + f, [
        [91, A + 2.7, z, 1, 0.96],
        [95, A + 2.3, z, 0.84, 0.82],
        [end, A + 1.4, z - 0.5, 0.64, 0.65],
        [end + 0.6, A + 1.3, z - 0.5, 0.12, 0.12],
      ]);
    }
    limb("thumb", [
      [86, A + 2, 4, 1.3, 1.3],
      [90, A + 1, 5.4, 1.1, 1.1],
      [94, A + 0.2, 5.9, 0.7, 0.8],
      [94.5, A + 0.2, 5.9, 0.1, 0.1],
    ]);
    const K = 90 + m.inseam * 0.48,
      F = H * 0.48 + 1.5,
      T = H * 0.49;
    limb("leg", [
      [76, T, -1, leg * 0.55, 7],
      [81, T, -1, leg * 0.99, 9.6],
      [86, T + 0.15, 0, leg * 1.05, 10.5 * mass],
      [93, T + 0.14, 0.35, leg * 1.065, 10.1 * mass],
      [101, T + 0.19, 0.85, leg * 0.98, 9.7 * mass],
      [K - 12, F - 0.9, 1.4, leg * 0.74, 7.5],
      [K - 4, F, 1, 5.2, 5.8],
      [K, F, 1.3, 4.9, 5.5],
      [K + 5, F, 0, 4.6, 5.3],
      [K + 14, F + 0.6, -1.5, 5.4 * mass, 6.7 * mass],
      [L - 14, F + 0.7, -1, 3.9, 4.6],
      [L - 5, F + 0.7, 0, 2.7, 3.5],
      [L, F + 0.7, 0, 3, 3.7],
      [L + 4, F + 0.7, 0, 2.7, 3.3],
    ]);
    const l = s > 0 ? m.left : m.right,
      w = m.width * 0.5,
      x = F + 0.7;
    limb(
      "foot",
      [
        [0, x, L + 3, 0.1, 0.1],
        [0.04, x, L + 2, w * 0.49, 3.2],
        [0.15, x, L + 1, w * 0.69, 5],
        [0.32, x + 0.42, L + 1, w * 0.67, 4.9],
        [0.49, x + 0.62, L + 2, w * 0.69, 3.8],
        [0.7, x, L + 3, w, 3],
        [0.79, x - 0.22, L + 3.6, w * 0.91, 2.4],
        [0.85, x - 0.8, L + 4, w * 0.69, 1.7],
        [0.88, x - 1.7, L + 4, 0.1, 0.1],
      ].map(([q, ...r]) => [q * l - 4, ...r]),
      { foot: true },
    );
    for (let i = 0; i < 5; i++) {
      const tx = x + w * [-0.71, -0.24, 0.14, 0.46, 0.72][i],
        tip = [1, 0.99, 0.958, 0.916, 0.87][i],
        tw = w * [0.256, 0.19, 0.17, 0.145, 0.125][i];
      limb(
        "toe " + i,
        [
          [0.73, tx, L + 4, 0.8 * tw, 1.2],
          [tip - 0.068, tx, L + 4, tw, 1.48 - i * 0.13],
          [tip - 0.025, tx, L + 4, 0.86 * tw, 1.29 - i * 0.12],
          [tip - 0.007, tx, L + 4, 0.52 * tw, 0.74 - i * 0.07],
          [tip, tx, L + 4, 0.12, 0.12],
        ].map(([q, ...r]) => [q * l - 4, ...r]),
        { foot: true },
      );
    }
  }
  return pieces;
}
if (typeof module !== "undefined") module.exports = { form, reference, types };
