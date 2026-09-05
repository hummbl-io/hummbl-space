import type { HeightField } from "./field.ts";

export type Polyline = { u: number; v: number }[];

const EDGE: Record<number, [number, number][]> = {
  1: [[3, 0]],
  2: [[0, 1]],
  3: [[3, 1]],
  4: [[1, 2]],
  5: [
    [3, 0],
    [1, 2],
  ],
  6: [[0, 2]],
  7: [[3, 2]],
  8: [[2, 3]],
  9: [[0, 2]],
  10: [
    [0, 1],
    [2, 3],
  ],
  11: [[1, 2]],
  12: [[1, 3]],
  13: [[0, 1]],
  14: [[0, 3]],
};

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

function edgePoint(
  edge: number,
  z0: number,
  z1: number,
  z2: number,
  z3: number,
  level: number,
): [number, number] {
  const t = (lo: number, hi: number) => {
    const d = hi - lo;
    if (d === 0) return 0.5;
    return (level - lo) / d;
  };
  switch (edge) {
    case 0:
      return [t(z0, z1), 0];
    case 1:
      return [1, t(z1, z2)];
    case 2:
      return [t(z3, z2), 1];
    default:
      return [0, t(z0, z3)];
  }
}

function cellLines(
  z0: number,
  z1: number,
  z2: number,
  z3: number,
  level: number,
): [[number, number], [number, number]][] {
  const b0 = z0 >= level ? 1 : 0;
  const b1 = z1 >= level ? 2 : 0;
  const b2 = z2 >= level ? 4 : 0;
  const b3 = z3 >= level ? 8 : 0;
  const idx = b0 | b1 | b2 | b3;
  if (idx === 0 || idx === 15) return [];
  const pairs = EDGE[idx] ?? [];
  return pairs.map(([e0, e1]) => [
    edgePoint(e0, z0, z1, z2, z3, level),
    edgePoint(e1, z0, z1, z2, z3, level),
  ]);
}

export function contourAt(field: HeightField, level: number): Polyline[] {
  const lines: Polyline[] = [];
  const { width, height, values } = field;
  for (let j = 0; j < height - 1; j += 1) {
    for (let i = 0; i < width - 1; i += 1) {
      const z0 = values[j * width + i] ?? 0;
      const z1 = values[j * width + i + 1] ?? 0;
      const z2 = values[(j + 1) * width + i + 1] ?? 0;
      const z3 = values[(j + 1) * width + i] ?? 0;
      const segs = cellLines(z0, z1, z2, z3, level);
      for (const [a, b] of segs) {
        lines.push([
          { u: lerp(i, i + 1, a[0]) / (width - 1), v: lerp(j, j + 1, a[1]) / (height - 1) },
          { u: lerp(i, i + 1, b[0]) / (width - 1), v: lerp(j, j + 1, b[1]) / (height - 1) },
        ]);
      }
    }
  }
  return lines;
}

export function contourLevels(zMin: number, zMax: number, count = 7): number[] {
  if (zMax <= zMin) return [zMin];
  const levels: number[] = [];
  for (let i = 1; i <= count; i += 1) {
    levels.push(zMin + ((zMax - zMin) * i) / (count + 1));
  }
  return levels;
}
