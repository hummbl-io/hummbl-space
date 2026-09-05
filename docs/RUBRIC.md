# Six-family scoring rubric (observed marks)

This rubric scores a **mark** (team, repo, session — not a nation) on the six Base120 families. It is not the Fitness Profile (Sensory / Emotive / Cognitive / Somatic / Relational / Temporal). Do not map those modes 1:1 onto these families.

Scale: 0–100 integer. Bands:

| Band | Meaning |
|---|---|
| 0–20 | Absent in the evidence window |
| 21–40 | Sporadic |
| 41–60 | Present, inconsistent |
| 61–80 | Practiced |
| 81–100 | Constitutive of how the mark operates |

Each family score needs a one-line evidence cite (path or artifact). Topology Index is computed (`topologyIndex`), never assigned by hand.

Observed marks **must** set `provenance.rater` and `provenance.rubric`.

Additional raters use `ratings[]` (see `docs/observed/_second-rater.md`). Those scores are stored, not averaged into `scores`.
