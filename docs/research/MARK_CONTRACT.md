# Mark contract

A mark is anything that can sit in HUMMBL space: a country (usually synthetic furniture), a team, a repo, or a session.

Required:

- `id`, `kind`, `name`
- `scores` for the six families in `[0, 100]`
- `scores.topology` equal to `topologyIndex(families)` (or omitted and filled)
- `provenance.status`: `synthetic` \| `observed`
- `provenance.source`, `provenance.asOf` (`YYYY-MM-DD`)
- if `observed`: `rater` and `rubric`

Parse with `parseMark`. Rejects missing provenance and hand-set TX that disagrees with the composite.
