import assert from "node:assert/strict";
import test from "node:test";
import { contourAt, contourLevels } from "./contour.ts";
import type { HeightField } from "./field.ts";

function ramp(): HeightField {
  const width = 5;
  const height = 5;
  const values = new Float64Array(width * height);
  for (let j = 0; j < height; j += 1) {
    for (let i = 0; i < width; i += 1) {
      values[j * width + i] = i * 10;
    }
  }
  return { width, height, values, zMin: 0, zMax: 40 };
}

test("contourLevels are strictly inside the range", () => {
  const levels = contourLevels(10, 90, 3);
  assert.equal(levels.length, 3);
  assert.ok(levels[0]! > 10);
  assert.ok(levels[2]! < 90);
});

test("a left-to-right ramp yields vertical contour segments", () => {
  const lines = contourAt(ramp(), 20);
  assert.ok(lines.length > 0);
  for (const line of lines) {
    const du = Math.abs((line[0]?.u ?? 0) - (line[1]?.u ?? 0));
    assert.ok(du < 0.3, "segments stay near a constant-u isoline");
  }
});
