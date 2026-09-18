import { parseMark } from "../validate.ts";
import type { Mark } from "../types.ts";

const asOf = "2026-09-05";
const rater = "grok-build";
const rubric = "docs/research/RUBRIC.md";

export const HUMMBL_SPACE_REPO_MARK: Mark = parseMark({
  id: "repo:hummbl-space",
  kind: "repo",
  name: "hummbl-space",
  scores: {
    perspective: 70,
    inversion: 82,
    composition: 68,
    decomposition: 88,
    recursion: 60,
    systems: 76,
  },
  provenance: {
    status: "observed",
    source: "docs/observed/repo-hummbl-space.md",
    asOf,
    rater,
    rubric,
    notes:
      "Scored from kernel source. Same rater as team:hummbl-llc — not an independent second rater.",
  },
});

export const HUMMBL_TOPOGRAPHY_REPO_MARK: Mark = parseMark({
  id: "repo:hummbl-topography",
  kind: "repo",
  name: "hummbl-topography",
  scores: {
    perspective: 78,
    inversion: 72,
    composition: 64,
    decomposition: 70,
    recursion: 55,
    systems: 70,
  },
  provenance: {
    status: "observed",
    source: "docs/observed/repo-hummbl-topography.md",
    asOf,
    rater,
    rubric,
    notes: "Scored from the relief app. Same rater as team:hummbl-llc.",
  },
});

export const HUMMBL_TOPOLOGY_REPO_MARK: Mark = parseMark({
  id: "repo:hummbl-topology",
  kind: "repo",
  name: "hummbl-topology",
  scores: {
    perspective: 66,
    inversion: 70,
    composition: 60,
    decomposition: 74,
    recursion: 50,
    systems: 62,
  },
  provenance: {
    status: "observed",
    source: "docs/observed/repo-hummbl-topology.md",
    asOf,
    rater,
    rubric,
    notes: "Scored from the globe app. Same rater as team:hummbl-llc.",
  },
});
