# Second rater

Primary scores on each observed mark are **grok-build**, one rater. Do not add a second grok-build rating.

To add an independent rating:

1. Copy this file to `docs/observed/<mark-id>-<rater>.md`.
2. Score the six families with `docs/research/RUBRIC.md`. Cite evidence. Do not set Topology Index.
3. Add a `ratings[]` entry on the mark fixture (`rater` must differ from `provenance.rater`).
4. `parseMark` will fill TX and reject a repeated rater.

Do **not** average ratings into `scores` until a written aggregation rule exists.

Template:

```json
{
  "rater": "YOUR_ID",
  "asOf": "YYYY-MM-DD",
  "scores": {
    "perspective": 0,
    "inversion": 0,
    "composition": 0,
    "decomposition": 0,
    "recursion": 0,
    "systems": 0
  },
  "notes": "Independent of grok-build. Evidence: …"
}
```
