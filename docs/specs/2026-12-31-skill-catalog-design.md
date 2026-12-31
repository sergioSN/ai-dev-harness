# A portable, revision-bound skill catalog

## Problem and scope

`scripts/harness_profile.py` names the six bundled skills. `evals/catalog.json`
describes three optional validator targets. A person choosing a skill needs
the actual inventory, its provenance and guidance on when to stop.

Publish one offline JSON export from an approved harness checkout. Cover
every bundled skill and a reviewed selection of optional upstream skills.
Keep the harness usable by itself. Exclude installation, client queries,
downloads, changes to pins, execution of recommendations and automatic selection.

## Contract

`make catalog` emits `{"schemaVersion":1,"revision":"…","entries":[…]}`.
The full Git commit of this checkout binds the manifest and all local
skills. A stable `key` combines a source alias and the skill `id`. Each
row also carries `source`, `revision`, `license`, `scope`, `clients`,
`permissions`, `bundle` and original guidance (`category`, `purpose`,
`when`, `avoid`, `example`, `complements` and `incompatible`).
Reference other rows by key. Keep same-name alternatives distinct.

Read tracked objects locally. Cross-check the managed inventory, the
evaluation pins and the existing offline example. A reviewed pin identifies
source material. License labels cover the stated source and do not clear
assets or services. Permission labels describe work to authorize separately.
A client can document a skill without exposing it in a particular session.

`make catalog-check REVISION=<reviewed-commit>` compares one JSON document
on standard input with a fresh export from that exact trusted checkout.
Reject any difference in data, including unknown versions, fields and pins,
repeated keys or entries. Reject invalid and oversized input without echoing
it. Whitespace and object field order can vary.

## Edge cases

- A missing or stale client observation stays unverified. Absence requires
  a complete check in the right context. An explicit policy exclusion is
  incompatible for that operation. None of these states proves activation.
- Reject a missing or ambiguous local skill and an unresolved or conflicting
  recommendation. Keep the text bundle restrictions in force.
- A checkout without the reviewed Git objects cannot export. A detached
  reader can retain a previously verified copy with its original revision.

## Pending decisions

| Decision | Blocks | Owner | Due |
| --- | --- | --- | --- |
| None for this scope | — | — | — |

## Alternatives considered

| Option | Reason to decline |
| --- | --- |
| Reuse the evaluation catalog as the inventory | Validator permissions cover a different activity and omit the bundled skills. |
| Commit a generated snapshot for every revision | Embedding a commit's own ID is circular. Generate it at export time. |
| Discover every upstream skill at run time | Discovery would require network access and bypass the review of names and licenses. |

## Acceptance

| ID | Automated evidence |
| --- | --- |
| C1 | A clean local commit produces deterministic JSON covering the exact managed inventory and reviewed external references. |
| C2 | Missing files, pin drift, invalid guidance, duplicate identities, unsupported schemas and altered snapshots fail closed. |
| C3 | CLI and Make agree offline, use literal revision arguments, and leave profiles and the worktree alone. |
| C4 | Both language paths expose the same commands. Existing profile, bundle and evaluation tests stay green. |

The maintainer reviews the pinned sources and notices (H1), walks through
one new-page choice, one UI refinement and one same-name decision (H2),
and confirms that a reader can tell which checks remain manual (H3).
Changing these criteria requires maintainer review.
