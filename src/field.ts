import type { Projected } from "./project.ts";

export type HeightField = {
  width: number;
  height: number;
  values: Float64Array;
  zMin: number;
  zMax: number;
};

function nearestK(
  points: Projected[],
  u: number,
  v: number,
  k: number,
): { p: Projected; d2: number }[] {
  const acc: { p: Projected; d2: number }[] = [];
  for (const p of points) {
    const du = p.u - u;
    const dv = p.v - v;
    const d2 = du * du + dv * dv;
    if (acc.length < k) {
      acc.push({ p, d2 });
      acc.sort((a, b) => a.d2 - b.d2);
      continue;
    }
    const last = acc[acc.length - 1];
    if (last && d2 < last.d2) {
      acc[acc.length - 1] = { p, d2 };
      acc.sort((a, b) => a.d2 - b.d2);
    }
  }
  return acc;
}

/** Inverse-distance field on the unit square. Not a measured DEM. */
export function idwGrid(
  points: Projected[],
  width: number,
  height: number,
  power = 2,
  k = 8,
): HeightField {
  const values = new Float64Array(width * height);
  if (points.length === 0) {
    return { width, height, values, zMin: 0, zMax: 0 };
  }
  let zMin = Infinity;
  let zMax = -Infinity;
  const take = Math.min(k, points.length);
  for (let j = 0; j < height; j += 1) {
    const v = height === 1 ? 0.5 : j / (height - 1);
    for (let i = 0; i < width; i += 1) {
      const u = width === 1 ? 0.5 : i / (width - 1);
      const near = nearestK(points, u, v, take);
      const hit = near.find((n) => n.d2 === 0);
      let z: number;
      if (hit) {
        z = hit.p.z;
      } else {
        let num = 0;
        let den = 0;
        for (const n of near) {
          const w = 1 / n.d2 ** (power / 2);
          num += n.p.z * w;
          den += w;
        }
        z = den === 0 ? (near[0]?.p.z ?? 0) : num / den;
      }
      values[j * width + i] = z;
      if (z < zMin) zMin = z;
      if (z > zMax) zMax = z;
    }
  }
  return { width, height, values, zMin, zMax };
}

export function sampleBilinear(field: HeightField, u: number, v: number): number {
  const x = u * (field.width - 1);
  const y = v * (field.height - 1);
  const i = Math.max(0, Math.min(field.width - 2, Math.floor(x)));
  const j = Math.max(0, Math.min(field.height - 2, Math.floor(y)));
  const fx = x - i;
  const fy = y - j;
  const a = field.values[j * field.width + i] ?? 0;
  const b = field.values[j * field.width + i + 1] ?? a;
  const c = field.values[(j + 1) * field.width + i] ?? a;
  const d = field.values[(j + 1) * field.width + i + 1] ?? a;
  return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy;
}
