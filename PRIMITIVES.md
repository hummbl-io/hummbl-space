# Primitives — hummbl-space

**Version:** v0.1

This document lists the modules and primitives provided by hummbl-space.

## Modules

| Module | Description |
|--------|-------------|
| `parseMark` | Mark contract — six Base120 family scores plus provenance (`synthetic` \| `observed`) |
| `topologyIndex` | Computed Topology Index from the six family scores |
| HUMMBL-space axes | east = Composition−Decomposition, north = Perspective−Inversion, up = Topology Index |
| Terrain math | IDW field interpolation, contour generation, hillshade computation |
| `OBSERVED_MARKS` | Observed catalog (team HUMMBL, LLC + atlas repos) — same rater, not inter-rater |

## Key Types

- **Mark** — scored observation with six family scores and provenance
- **Provenance** — `synthetic` or `observed` (observed requires rater + rubric)
- **TopologyIndex** — computed value, never a free field
