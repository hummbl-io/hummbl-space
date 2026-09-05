export type FamilyId =
  | "perspective"
  | "inversion"
  | "composition"
  | "decomposition"
  | "recursion"
  | "systems";

export type MetricId = "topology" | FamilyId;

export type Scores = Record<FamilyId, number> & { topology: number };

export type MetricDef = {
  id: MetricId;
  short: string;
  label: string;
  family: FamilyId | null;
  blurb: string;
};

export type MarkKind = "country" | "team" | "repo" | "session";

export type ProvenanceStatus = "synthetic" | "observed";

export type Provenance = {
  status: ProvenanceStatus;
  /** Path or locator for the score source. */
  source: string;
  /** Calendar date the scores were assigned, YYYY-MM-DD. */
  asOf: string;
  rater?: string;
  rubric?: string;
  notes?: string;
};

export type Mark = {
  id: string;
  kind: MarkKind;
  name: string;
  scores: Scores;
  provenance: Provenance;
};
