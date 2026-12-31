# Choose a skill offline

[Español](skill-catalog.es.md) · [Setup](../README.md) · [Source notices](../THIRD_PARTY_NOTICES.md)

Start with the task. Use the existing project rules and choose the smallest
set of skills that helps. `make catalog` prints the bundled inventory and
reviewed optional references as JSON. It reads local Git objects without
installing skills, contacting clients or starting a model.

| Need | Consider | Stop when |
| --- | --- | --- |
| A new seed library page | `hallmark/hallmark` for visual direction | An existing page needs an explicit audit or redesign request. An audit stays read-only. |
| More legible filters | `impeccable/impeccable` for targeted refinement | The team still needs to choose a visual direction. |
| A failing booking rule | `harness/diagnosing-bugs` to isolate it, then `harness/tdd` for the fix | The client already resolves `tdd` to another source. Check the conflict first. |
| An unclear proposal | `pocock/grill-me` for questions | The brief is settled. Review tracker access before considering `pocock/to-spec`. |

## Save and check a copy

Use a trusted checkout with this command, Git and Python 3. Verify the
source and the full lowercase commit ID independently before running any
checkout code. Set `REVIEWED` to that SHA and `SNAPSHOT` to a new file
outside the checkout. Keep the last verified copy until both commands pass.

```sh
make catalog REVISION="$REVIEWED" > "$SNAPSHOT"
make catalog-check REVISION="$REVIEWED" < "$SNAPSHOT"
```

Export defaults to the current `HEAD`. Check requires the pin on the Make
command line. Both compare a supplied pin with `HEAD`. From another directory
use `make --no-print-directory -C "$CHECKOUT"` to keep Make messages out of
the JSON. Without Make, use the same entry point directly.

```sh
python3 -B scripts/skill_catalog.py --revision "$REVIEWED" > "$SNAPSHOT"
python3 -B scripts/skill_catalog.py --check --revision "$REVIEWED" < "$SNAPSHOT"
```

Successful checks are silent. After exit code 2, inspect the
trusted commit, local Git objects, exporter files and metadata. Never take
the trusted SHA from the submitted document. Use a fresh export after a
reviewed update. A disconnected reader can label its last checked copy
with that revision. If none exists, show that the source is unavailable.

## Read version 1

Only the export is the portable contract. It contains integer
`schemaVersion` 1, the harness `revision` and `entries` sorted by `key`.
The checker accepts one UTF-8 JSON document up to 65,536 bytes. It compares
all data with the trusted export, allowing object field order and whitespace
to vary. Reject repeated keys, duplicate rows, unknown versions, revisions
and changes to guidance. Treat strings as data. Never execute an example,
fetch a URL or open a local file based on an imported field.

| Field | Meaning |
| --- | --- |
| `key`, `id` | Stable `alias/id` and the client name. Preserve the source and revision with any choice. |
| `source`, `revision`, `path`, `license` | Public repository, exact source commit, one reviewed location and its license label. Use the path for review only. |
| `scope` | `harness` for bundled skills. `project-opt-in` for optional references requiring a separate choice. |
| `category`, `purpose`, `when`, `avoid`, `example` | Original guidance for a particular task. |
| `complements`, `incompatible` | Possible follow-ups and conflicting names from other origins. Resolve keys within this export. |
| `permissions` | Activities to review for the suggested use. No grants or exhaustive security audit. |
| `clients` | `documented` or `unverified` for each client family. Client documentation alone cannot establish live support for an individual skill. |
| `bundle` | `not-applicable` for core skills, `incompatible` for reserved external names and `unverified` otherwise. |

A generic installer flag alone leaves a client unverified. For Impeccable,
`path` points to the Codex layout. OpenCode has its own upstream layout.

Review project reads and edits (`read-project`, `edit-project`), local
checks (`run-checks`), conversation or history access (`read-context`,
`read-history`), delegation (`delegate`) and tracker access (`read-tracker`,
`write-tracker`) separately. Defer `retro` until history access is approved.
External products, hooks, validators, services and assets need their own
review. See the [license limits](../THIRD_PARTY_NOTICES.md).

## Keep evidence separate

- A missing, partial or stale observation means **unverified**. An omitted
  optional entry says nothing about the client.
- Report **absent** only after a fresh, complete check of the right client,
  account, project and profile. A matching name alone leaves origin unverified.
- Report **incompatible** for a specific known restriction. Hallmark has
  evaluation metadata but the text installer reserves its name.
  `pocock/writing-for-agents` has an [example bundle](skill-bundle.md)
  and still needs source, license, digest and collision checks.

Track preference, files on disk, live discovery and observed activation
separately. Recheck after changing client, account, project, pin or access.
OpenChamber uses its connected OpenCode runtime. The exporter reads
[reviewed guidance](../catalog/guidance.json), checks the managed skills
and cross-checks existing [evaluation pins](../evals/catalog.json) and the
[offline example](writing-for-agents.json). Validator permissions stay
limited to the evaluation. A catalog check cannot satisfy the bundle
installer's separate `CATALOG_CHECKED` attestation.
