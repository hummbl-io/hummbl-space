import assert from "node:assert/strict";
import test from "node:test";
import { idwGrid, sampleBilinear } from "./field.ts";

test("a single peak interpolates to itself at the mark", () => {
  const field = idwGrid([{ u: 0.5, v: 0.5, z: 80 }], 9, 9);
  const mid = field.values[4 * 9 + 4];
  assert.equal(mid, 80);
});

test("two peaks keep their own heights", () => {
  const field = idwGrid(
    [
      { u: 0, v: 0.5, z: 20 },
      { u: 1, v: 0.5, z: 80 },
    ],
    5,
    3,
  );
  assert.equal(field.values[1 * 5 + 0], 20);
  assert.equal(field.values[1 * 5 + 4], 80);
  const mid = field.values[1 * 5 + 2] ?? 0;
  assert.ok(mid > 20 && mid < 80, `mid=${mid}`);
});

test("bilinear sample is in range", () => {
  const field = idwGrid(
    [
      { u: 0.2, v: 0.2, z: 40 },
      { u: 0.8, v: 0.8, z: 90 },
    ],
    8,
    8,
  );
  const z = sampleBilinear(field, 0.5, 0.5);
  assert.ok(z >= field.zMin && z <= field.zMax);
});
