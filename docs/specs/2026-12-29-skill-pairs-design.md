# Compare optional skills offline

## Problem and scope
A passing output cannot establish activation or validator use. Compare two
redacted observations of the same task without invoking models or installers.

## Design
Use the existing observation scorer and strict JSON helpers. Check both
outputs with the same local predicate. Score activation and the validator
event separately. A reviewed catalog describes optional project candidates.
No changes to installation, permissions, pins or running environments.

## Acceptance
- A1. Report both outputs and a delta only for matched observations.
- A2. Reject unexpected activation, false success and inconsistent evidence.
- A3. Keep unknown evidence pending and distinguish a confirmed skipped check.
- A4. Require pinned project-only catalog metadata. Never execute a catalog value.
- H1. A maintainer reviews the catalog, privacy and rollout before adoption.

## Alternatives and open decisions
Avoid live comparisons that would require new sessions or weakening gates.
The maintainer decides whether to authorize a future project pilot.
