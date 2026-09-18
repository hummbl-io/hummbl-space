# Observed mark: repo hummbl-space

- **id**: `repo:hummbl-space`
- **kind**: repo
- **asOf**: 2026-09-05
- **rater**: grok-build (same rater as `team:hummbl-llc`, not independent)
- **rubric**: `docs/research/RUBRIC.md`

| Family | Score | Evidence |
|---|---|---|
| Perspective | 70 | Axes named as HUMMBL space, not Earth (`src/project.ts`) |
| Inversion | 82 | `parseMark` rejects missing rater and disagreeing TX (`src/validate.ts`) |
| Composition | 68 | One package composes marks + metrics + field |
| Decomposition | 88 | Types, validate, project, field, contour, hillshade as separate modules |
| Recursion | 60 | First kernel cut; no score-revision loop yet |
| Systems | 76 | Shared import surface for both apps (`src/index.ts`) |
| Topology Index | *(computed)* | `topologyIndex()` |
