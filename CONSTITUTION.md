# CONSTITUTION.md — hummbl-space

**Status:** v0.1
**Steward:** HUMMBL Research Institute
**Approving human:** Reuben Bowlby
**Source of record:** git

## 1. Identity

`hummbl-io/hummbl-space` — Shared kernel for HUMMBL Topology and Topography. TypeScript package providing mark contracts, HUMMBL-space axes, and terrain math.

- **Class:** library
- **Visibility:** public
- **License:** Apache-2.0
- **Validation:** `npm test && npm run typecheck`

## 2. Scope

This constitution operates under the HUMMBL Repo Standard. This constitution may be stricter, never weaker.

## 3. Protected invariants

1. **Mark provenance.** Marks without provenance are invalid. `observed` requires rater + rubric.
2. **No Fitness Profile aliasing.** Do not alias Fitness Profile modes to Base120 families.
3. **Topology Index integrity.** Topology Index is `topologyIndex()`, never a free field that disagrees with the six.
4. **Apache-2.0 license.** The license is Apache-2.0, unchanged.
5. **Receipt integrity.** Any KRINEIA chain is append-only and SHA-256-chained.

## 4. Normative files

- `CONSTITUTION.md`
- `KRINEIA.md`
- `AGENTS.md`
- `SECURITY.md`
- `hummbl.repo.yaml`

## 5. Authority

- **Steward:** HUMMBL Research Institute
- **Approving human:** Reuben Bowlby
- **Agent operating contract:** `AGENTS.md`
- **Receipt manifest:** `KRINEIA.md`

## 6. Receipt-triggering changes

- Any edit to `CONSTITUTION.md`, `KRINEIA.md`, `AGENTS.md`, or `SECURITY.md`
- Any change to a protected invariant (Section 3)
- Any release or version bump

## 7. Amendment

Changes to this constitution require: a PR, a KRINEIA receipt, and human approval (Reuben Bowlby).
