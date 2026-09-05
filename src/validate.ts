import { FAMILIES, topologyIndex } from "./metrics.ts";
import type { FamilyId, Mark, MarkKind, Provenance, ProvenanceStatus, Scores } from "./types.ts";

const KINDS: MarkKind[] = ["country", "team", "repo", "session"];
const STATUSES: ProvenanceStatus[] = ["synthetic", "observed"];
const DATE = /^\d{4}-\d{2}-\d{2}$/;

export class MarkError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "MarkError";
  }
}

function isRecord(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function scoreValue(v: unknown, key: string): number {
  if (typeof v !== "number" || !Number.isFinite(v)) {
    throw new MarkError(`scores.${key} must be a finite number`);
  }
  if (v < 0 || v > 100) {
    throw new MarkError(`scores.${key} must be in [0, 100]`);
  }
  return v;
}

export function parseProvenance(input: unknown): Provenance {
  if (!isRecord(input)) throw new MarkError("provenance must be an object");
  const status = input.status;
  if (status !== "synthetic" && status !== "observed") {
    throw new MarkError("provenance.status must be synthetic or observed");
  }
  const source = input.source;
  if (typeof source !== "string" || source.trim() === "") {
    throw new MarkError("provenance.source is required");
  }
  const asOf = input.asOf;
  if (typeof asOf !== "string" || !DATE.test(asOf)) {
    throw new MarkError("provenance.asOf must be YYYY-MM-DD");
  }
  const provenance: Provenance = { status, source: source.trim(), asOf };
  if (typeof input.rater === "string" && input.rater.trim()) {
    provenance.rater = input.rater.trim();
  }
  if (typeof input.rubric === "string" && input.rubric.trim()) {
    provenance.rubric = input.rubric.trim();
  }
  if (typeof input.notes === "string" && input.notes.trim()) {
    provenance.notes = input.notes.trim();
  }
  if (status === "observed") {
    if (!provenance.rater) throw new MarkError("observed marks require provenance.rater");
    if (!provenance.rubric) throw new MarkError("observed marks require provenance.rubric");
  }
  return provenance;
}

export function parseScores(input: unknown): Scores {
  if (!isRecord(input)) throw new MarkError("scores must be an object");
  const family = {} as Record<FamilyId, number>;
  for (const id of FAMILIES) {
    family[id] = scoreValue(input[id], id);
  }
  const expected = topologyIndex(family);
  if (input.topology === undefined) {
    return { ...family, topology: expected };
  }
  const given = scoreValue(input.topology, "topology");
  if (given !== expected) {
    throw new MarkError(`scores.topology is ${given} but topologyIndex is ${expected}`);
  }
  return { ...family, topology: given };
}

export function parseMark(input: unknown): Mark {
  if (!isRecord(input)) throw new MarkError("mark must be an object");
  const id = input.id;
  if (typeof id !== "string" || id.trim() === "") {
    throw new MarkError("id is required");
  }
  const kind = input.kind;
  if (typeof kind !== "string" || !KINDS.includes(kind as MarkKind)) {
    throw new MarkError(`kind must be one of ${KINDS.join(", ")}`);
  }
  const name = input.name;
  if (typeof name !== "string" || name.trim() === "") {
    throw new MarkError("name is required");
  }
  return {
    id: id.trim(),
    kind: kind as MarkKind,
    name: name.trim(),
    scores: parseScores(input.scores),
    provenance: parseProvenance(input.provenance),
  };
}

export function assertMark(mark: Mark): Mark {
  return parseMark(mark);
}

export { STATUSES };
