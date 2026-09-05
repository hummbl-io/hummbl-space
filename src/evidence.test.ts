import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import test from "node:test";
import { OBSERVED_MARKS } from "./fixtures/observed.ts";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

test("every observed mark has an evidence file at provenance.source", () => {
  for (const mark of OBSERVED_MARKS) {
    const path = join(root, mark.provenance.source);
    assert.ok(existsSync(path), `missing ${mark.provenance.source} for ${mark.id}`);
  }
});
