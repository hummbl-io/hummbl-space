import assert from "node:assert/strict";
import test from "node:test";
import { layoutCatalog } from "./layout.ts";
import { parseMark } from "./validate.ts";
import type { Mark } from "./types.ts";

function mark(
  id: string,
  status: "synthetic" | "observed",
  composition: number,
  decomposition: number,
): Mark {
  const scores = {
    perspective: 50,
    inversion: 50,
    composition,
    decomposition,
    recursion: 50,
    systems: 50,
  };
  return parseMark({
    id,
    kind: status === "observed" ? "repo" : "country",
    name: id,
    scores,
    provenance:
      status === "observed"
        ? {
            status,
            source: "t.md",
            asOf: "2026-09-05",
            rater: "t",
            rubric: "RUBRIC.md",
          }
        : { status, source: "t.md", asOf: "2026-09-05" },
  });
}

test("observed layout fills the unit square for observed marks", () => {
  const marks = [
    mark("country:wide-west", "synthetic", 10, 90),
    mark("country:wide-east", "synthetic", 90, 10),
    mark("repo:a", "observed", 48, 52),
    mark("repo:b", "observed", 55, 45),
  ];
  const observed = layoutCatalog(marks, "observed").filter(
    (row) => row.mark.provenance.status === "observed",
  );
  const us = observed.map((row) => row.projected.u);
  assert.ok(Math.min(...us) < 0.15);
  assert.ok(Math.max(...us) > 0.85);
});

test("all layout keeps synthetic extremes on the rim", () => {
  const marks = [
    mark("country:wide-west", "synthetic", 10, 90),
    mark("country:wide-east", "synthetic", 90, 10),
    mark("repo:a", "observed", 50, 50),
  ];
  const laid = layoutCatalog(marks, "all");
  const west = laid.find((row) => row.mark.id === "country:wide-west");
  const east = laid.find((row) => row.mark.id === "country:wide-east");
  assert.ok((west?.projected.u ?? 1) < 0.15);
  assert.ok((east?.projected.u ?? 0) > 0.85);
});
