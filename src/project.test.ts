import assert from "node:assert/strict";
import test from "node:test";
import { boundsOf, project, spacePoint } from "./project.ts";
import type { Scores } from "./types.ts";

function scores(partial: Partial<Scores>): Scores {
  return {
    perspective: 50,
    inversion: 50,
    composition: 50,
    decomposition: 50,
    recursion: 50,
    systems: 50,
    topology: 50,
    ...partial,
  };
}

test("X is composition minus decomposition", () => {
  const p = spacePoint(scores({ composition: 80, decomposition: 20 }));
  assert.equal(p.x, 60);
});

test("Y is perspective minus inversion", () => {
  const p = spacePoint(scores({ perspective: 30, inversion: 70 }));
  assert.equal(p.y, -40);
});

test("Z is the topology index as given", () => {
  const p = spacePoint(scores({ topology: 77 }));
  assert.equal(p.z, 77);
});

test("project maps bounds corners to unit square", () => {
  const a = { x: -10, y: -5, z: 40 };
  const b = { x: 10, y: 5, z: 80 };
  const bounds = boundsOf([a, b]);
  const pa = project(a, bounds);
  const pb = project(b, bounds);
  assert.ok(pa.u < 0.2);
  assert.ok(pa.v < 0.2);
  assert.ok(pb.u > 0.8);
  assert.ok(pb.v > 0.8);
});
