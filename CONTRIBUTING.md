# Contributing to hummbl-space

Thank you for considering contributing to hummbl-space.

## Development Setup

```bash
git clone https://github.com/hummbl-io/hummbl-space.git
cd hummbl-space
npm install
npm test
npm run typecheck
```

## Pull Request Process

1. **Branch naming:** `type/description`
2. **Commit format:** Conventional Commits — `fix:`, `feat:`, `docs:`, `test:`, `refactor:`
3. **PR description:** Include what changed and why, test plan, and any breaking changes
4. **One concern per PR:** Do not bundle unrelated changes

## Code Standards

- TypeScript with strict type checking
- Marks require provenance — no marks without `synthetic` or `observed` provenance
- Observed marks require rater + rubric
- Do not alias Fitness Profile modes to Base120 families
- Apache 2.0 license

## Questions?

- **Technical:** Open an issue with the `question` label
- **Security:** Email security@hummbl.io
