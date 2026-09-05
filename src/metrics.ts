import type { FamilyId, MetricDef, MetricId, Scores } from "./types.ts";

export const FAMILIES: FamilyId[] = [
  "perspective",
  "inversion",
  "composition",
  "decomposition",
  "recursion",
  "systems",
];

export const METRICS: MetricDef[] = [
  {
    id: "topology",
    short: "TX",
    label: "Topology Index",
    family: null,
    blurb:
      "Composite of the six Base120 families. How densely a mark sits in HUMMBL space.",
  },
  {
    id: "perspective",
    short: "P",
    label: "Perspective",
    family: "perspective",
    blurb: "Range of viewpoints and framing. High scores reframe before they act.",
  },
  {
    id: "inversion",
    short: "IN",
    label: "Inversion",
    family: "inversion",
    blurb: "Pressure to solve by avoiding failure. Premortem density, via negativa.",
  },
  {
    id: "composition",
    short: "CO",
    label: "Composition",
    family: "composition",
    blurb: "Synergy of parts. Subsystems combine into something the pieces do not hold alone.",
  },
  {
    id: "decomposition",
    short: "DE",
    label: "Decomposition",
    family: "decomposition",
    blurb: "How finely a system can be factored without losing the thing being studied.",
  },
  {
    id: "recursion",
    short: "RE",
    label: "Recursion",
    family: "recursion",
    blurb: "Iterative tempo. Feedback harvest, self-similar improvement across scales.",
  },
  {
    id: "systems",
    short: "SY",
    label: "Systems",
    family: "systems",
    blurb: "Leverage, stocks and flows, archetypes.",
  },
];

export const METRIC_BY_ID: Record<MetricId, MetricDef> = Object.fromEntries(
  METRICS.map((m) => [m.id, m]),
) as Record<MetricId, MetricDef>;

export const FAMILY_WEIGHT: Record<FamilyId, number> = {
  perspective: 0.12,
  inversion: 0.12,
  composition: 0.18,
  decomposition: 0.18,
  recursion: 0.18,
  systems: 0.22,
};

export function topologyIndex(scores: Omit<Scores, "topology">): number {
  let sum = 0;
  for (const id of FAMILIES) sum += scores[id] * FAMILY_WEIGHT[id];
  return Math.round(sum);
}

export function withTopologyIndex(family: Omit<Scores, "topology">): Scores {
  return { ...family, topology: topologyIndex(family) };
}

export function getScore(scores: Scores, metric: MetricId): number {
  return scores[metric];
}
