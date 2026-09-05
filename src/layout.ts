import { boundsOf, project, spacePoint, type Projected, type SpacePoint } from "./project.ts";
import type { Mark } from "./types.ts";

export type FieldSource = "all" | "observed";

export type LaidOutMark = {
  mark: Mark;
  space: SpacePoint;
  projected: Projected;
};

export function marksForSource(marks: Mark[], source: FieldSource): Mark[] {
  if (source === "observed") {
    return marks.filter((m) => m.provenance.status === "observed");
  }
  return marks;
}

/** Project every mark into bounds taken from the active source set. */
export function layoutCatalog(marks: Mark[], source: FieldSource): LaidOutMark[] {
  const boundSet = marksForSource(marks, source);
  const bounds = boundsOf(boundSet.map((m) => spacePoint(m.scores)));
  return marks.map((mark) => {
    const space = spacePoint(mark.scores);
    return { mark, space, projected: project(space, bounds) };
  });
}
