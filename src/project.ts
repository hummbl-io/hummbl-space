import type { Scores } from "./types.ts";

/**
 * HUMMBL-space axes.
 * X = composition − decomposition
 * Y = perspective − inversion
 * Z = topology index
 */
export type SpacePoint = {
  x: number;
  y: number;
  z: number;
};

export type SpaceBounds = {
  xMin: number;
  xMax: number;
  yMin: number;
  yMax: number;
  zMin: number;
  zMax: number;
};

export type Projected = {
  u: number;
  v: number;
  z: number;
};

export function spacePoint(scores: Scores): SpacePoint {
  return {
    x: scores.composition - scores.decomposition,
    y: scores.perspective - scores.inversion,
    z: scores.topology,
  };
}

function pad(min: number, max: number, fraction = 0.08): [number, number] {
  if (max <= min) return [min - 1, max + 1];
  const span = max - min;
  return [min - span * fraction, max + span * fraction];
}

export function boundsOf(points: SpacePoint[]): SpaceBounds {
  if (points.length === 0) {
    return { xMin: -1, xMax: 1, yMin: -1, yMax: 1, zMin: 0, zMax: 1 };
  }
  let xMin = Infinity;
  let xMax = -Infinity;
  let yMin = Infinity;
  let yMax = -Infinity;
  let zMin = Infinity;
  let zMax = -Infinity;
  for (const p of points) {
    if (p.x < xMin) xMin = p.x;
    if (p.x > xMax) xMax = p.x;
    if (p.y < yMin) yMin = p.y;
    if (p.y > yMax) yMax = p.y;
    if (p.z < zMin) zMin = p.z;
    if (p.z > zMax) zMax = p.z;
  }
  const [pxMin, pxMax] = pad(xMin, xMax);
  const [pyMin, pyMax] = pad(yMin, yMax);
  return { xMin: pxMin, xMax: pxMax, yMin: pyMin, yMax: pyMax, zMin, zMax };
}

export function project(point: SpacePoint, bounds: SpaceBounds): Projected {
  const xSpan = bounds.xMax - bounds.xMin || 1;
  const ySpan = bounds.yMax - bounds.yMin || 1;
  return {
    u: (point.x - bounds.xMin) / xSpan,
    v: (point.y - bounds.yMin) / ySpan,
    z: point.z,
  };
}
