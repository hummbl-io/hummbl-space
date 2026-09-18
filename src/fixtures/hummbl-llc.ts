import { parseMark } from "../validate.ts";
import type { Mark } from "../types.ts";

/**
 * First observed mark. Single rater, written rubric, not Fitness Profile modes.
 * TX is filled by topologyIndex — do not hand-set it.
 */
export const HUMMBL_LLC_MARK: Mark = parseMark({
  id: "team:hummbl-llc",
  kind: "team",
  name: "HUMMBL, LLC",
  scores: {
    perspective: 74,
    inversion: 78,
    composition: 72,
    decomposition: 80,
    recursion: 76,
    systems: 82,
  },
  provenance: {
    status: "observed",
    source: "docs/observed/hummbl-llc.md",
    asOf: "2026-09-05",
    rater: "grok-build",
    rubric: "docs/research/RUBRIC.md",
    notes:
      "Single-rater first mark from fleet artifacts. Low confidence. Not a country score. Not Fitness Profile modes.",
  },
});
