import assert from "node:assert/strict";
import test from "node:test";
import { HUMMBL_LLC_MARK } from "./fixtures/hummbl-llc.ts";
import { OBSERVED_MARKS } from "./fixtures/observed.ts";
import { topologyIndex } from "./metrics.ts";
import { MarkError, parseMark } from "./validate.ts";

const family = {
  perspective: 74,
  inversion: 78,
  composition: 72,
  decomposition: 80,
  recursion: 76,
  systems: 82,
};

test("observed mark requires rater and rubric", () => {
  assert.throws(
    () =>
      parseMark({
        id: "team:x",
        kind: "team",
        name: "X",
        scores: family,
        provenance: { status: "observed", source: "x.md", asOf: "2026-09-05" },
      }),
    MarkError,
  );
});

test("synthetic mark does not require rater", () => {
  const mark = parseMark({
    id: "country:840",
    kind: "country",
    name: "United States",
    scores: family,
    provenance: { status: "synthetic", source: "sample.ts", asOf: "2026-09-05" },
  });
  assert.equal(mark.provenance.status, "synthetic");
});

test("topology is filled when omitted and rejected when wrong", () => {
  const ok = parseMark({
    id: "team:x",
    kind: "team",
    name: "X",
    scores: family,
    provenance: {
      status: "observed",
      source: "x.md",
      asOf: "2026-09-05",
      rater: "r",
      rubric: "RUBRIC.md",
    },
  });
  assert.equal(ok.scores.topology, topologyIndex(family));
  assert.throws(
    () =>
      parseMark({
        id: "team:x",
        kind: "team",
        name: "X",
        scores: { ...family, topology: 1 },
        provenance: {
          status: "observed",
          source: "x.md",
          asOf: "2026-09-05",
          rater: "r",
          rubric: "RUBRIC.md",
        },
      }),
    /topologyIndex/,
  );
});

test("HUMMBL LLC fixture is a valid observed team mark", () => {
  assert.equal(HUMMBL_LLC_MARK.kind, "team");
  assert.equal(HUMMBL_LLC_MARK.provenance.status, "observed");
  assert.equal(HUMMBL_LLC_MARK.scores.topology, topologyIndex(family));
});

test("additional ratings cannot reuse the primary rater", () => {
  assert.throws(
    () =>
      parseMark({
        id: "team:x",
        kind: "team",
        name: "X",
        scores: family,
        provenance: {
          status: "observed",
          source: "x.md",
          asOf: "2026-09-05",
          rater: "grok-build",
          rubric: "RUBRIC.md",
        },
        ratings: [
          {
            rater: "grok-build",
            asOf: "2026-09-05",
            scores: family,
          },
        ],
      }),
    /repeat/,
  );
});

test("observed catalog has unique ids and every entry parses as observed", () => {
  const ids = OBSERVED_MARKS.map((m) => m.id);
  assert.equal(new Set(ids).size, ids.length);
  assert.ok(ids.includes("team:hummbl-llc"));
  assert.ok(ids.includes("repo:hummbl-space"));
  for (const mark of OBSERVED_MARKS) {
    const parsed = parseMark(mark);
    assert.equal(parsed.provenance.status, "observed");
    assert.ok(parsed.provenance.rater);
    assert.ok(parsed.provenance.rubric);
  }
});
