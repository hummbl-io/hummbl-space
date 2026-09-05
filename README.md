# hummbl-space

Shared kernel for HUMMBL Topology and Topography.

- **Mark contract** — `parseMark`: six Base120 family scores plus provenance (`synthetic` | `observed`)
- **HUMMBL-space axes** — east = Composition−Decomposition, north = Perspective−Inversion, up = Topology Index
- **Terrain math** — IDW field, contours, hillshade

Topology Index is computed. Observed marks need a rater and a rubric. Fitness Profile modes are a different six — do not map them here.

```powershell
cd $env:USERPROFILE\PROJECTS\hummbl-space
npm test
npm run typecheck
```

Observed catalog: `OBSERVED_MARKS` (team HUMMBL, LLC + the three atlas repos). Same rater — not inter-rater. See `docs/observed/`.
