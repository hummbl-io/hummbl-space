# CLAUDE.md

## Project

**hummbl-space** — Shared kernel for HUMMBL Topology and Topography. TypeScript package providing mark contracts, HUMMBL-space axes, and terrain math.

## Commands

```bash
npm install
npm test
npm run typecheck
```

## Architecture

- `src/` — TypeScript source for mark contract, topology index, and terrain math
- `docs/` — Documentation including observed marks catalog

## Key Primitives

- **parseMark** — six Base120 family scores plus provenance (`synthetic` | `observed`)
- **topologyIndex** — computed from the six, never a free field
- **HUMMBL-space axes** — east = Composition−Decomposition, north = Perspective−Inversion, up = Topology Index
- **Terrain math** — IDW field, contours, hillshade

## Key Conventions

- TypeScript with strict type checking
- Marks without provenance are invalid
- Observed marks require rater + rubric
- Do not alias Fitness Profile modes to Base120 families
- Topology Index is `topologyIndex()`, never a free field
- Apache 2.0 license
- Conventional Commits
