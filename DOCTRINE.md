# DOCTRINE.md — hummbl-space

**Status:** v0.1
**Steward:** HUMMBL Research Institute

## 1. Thesis

hummbl-space is the shared kernel for HUMMBL Topology and Topography. The core bet is that spatial reasoning — both graph-topological and terrain-topographical — needs a unified mark contract with provenance tracking. Marks carry six Base120 family scores plus provenance (`synthetic` | `observed`), and the HUMMBL-space axes (east = Composition−Decomposition, north = Perspective−Inversion, up = Topology Index) provide a coherent coordinate system for fleet reasoning.

## 2. Conceptual vocabulary

- **Mark** — a scored observation with six Base120 family scores plus provenance (`synthetic` | `observed`).
- **Topology Index** — a computed value from the six family scores, never a free field.
- **HUMMBL-space axes** — east = Composition−Decomposition, north = Perspective−Inversion, up = Topology Index.
- **Terrain math** — IDW field interpolation, contour generation, hillshade computation.
- **Observed marks** — require a rater and a rubric; do not score without a sourced instrument.

## 3. Design principles

1. **Provenance required.** Marks without provenance are invalid.
2. **Observed needs rater + rubric.** Do not score nations without a sourced instrument.
3. **No Fitness Profile aliasing.** Fitness Profile modes are a different six — do not map them here.
4. **Topology Index is computed.** Never a free field that disagrees with the six.

## 4. Boundaries

hummbl-space provides the shared kernel; hummbl-topology and hummbl-topography are consumers. It does not define fleet governance or agent orchestration.

## 5. Open questions

- How should inter-rater reliability be measured for observed marks?
- Should the terrain math support additional interpolation methods beyond IDW?
- How should the mark contract handle missing or partial family scores?
