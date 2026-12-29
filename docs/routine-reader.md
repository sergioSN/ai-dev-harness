# Inspect a reviewed Git snapshot offline

[Español](routine-reader.es.md) · [Policy](routine-policy.md)

This Linux/WSL reader counts commit parents and root entries, including
symlinks and submodules. It never follows entries, opens a project, invokes
Git or runs input commands. It accepts SHA-1 Git objects only.

## Prepare a private copy

Use a trusted local host and a reviewed harness checkout. Verify the repository,
project ID and full commit SHA independently. From the harness root set
`PROJECT` to a trusted local clone and `REV` to its reviewed SHA. These
preparation commands run outside the reader. Use a private local filesystem
with working flock, atomic rename and fsync. Each file must fit in 65,536 bytes.

```sh
BOX=$(mktemp -d /tmp/routine.XXXXXXXX)
cp docs/routine-reader.json "$BOX/policy.json"
GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 git --no-replace-objects -C "$PROJECT" cat-file commit "$REV" > "$BOX/commit.raw"
GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 git --no-replace-objects -C "$PROJECT" cat-file tree "$REV^{tree}" > "$BOX/tree.raw"
python3 -I -B -S scripts/routine_reader.py "$BOX" demo "$REV"
```

The sample grants only two free reads to `demo`. Review both scopes before
use. The host must supply current policy and bind the project to the SHA.
The reader checks both grants, hashes the commit and checks the tree against
its first header. Preview reads these inputs but creates no state. The ID
binds the reader contract version and the exact policy and object bytes.

## Confirm and resume

After review, set `ID` to the preview ID. To pause after the first action run

```sh
python3 -I -B -S scripts/routine_reader.py "$BOX" demo "$REV" --apply "$ID" --step
```

Keep the returned `receipt` separately as `RECEIPT`. Recheck authority.
Resume only a confirmed pause with the same inputs and trusted receipt.

```sh
python3 -I -B -S scripts/routine_reader.py "$BOX" demo "$REV" --resume "$RECEIPT"
```

Omit `--step` for both actions in one call. Each directory allows one run,
two actions, zero retries and one cumulative second of diagnostic work
(`elapsed_ns`, excluding staging, validation, state I/O and pauses).
An exclusive directory lock serializes cooperating readers. The reader
reserves each action in `state.json` before inspecting bytes in memory.
It writes only that summary and its temporary replacement. A completed run
cannot resume. Treat any nonzero exit, missing output, pending reservation
or leftover temporary file as a stop. Reconcile manually before another run.

## Trust boundary

Use a dedicated owner-only directory (0700) outside all checkouts. Keep it
and its parents safe from concurrent edits. Never take the receipt from
untrusted state. Checksums detect changed bytes under a trusted reference.
They cannot authenticate a reviewer, prevent rollback by the same user,
or coordinate copied directories. The host must enforce those constraints,
stop on revocation and protect or remove the staged data after review.
The raw files contain names and commit text. Only share the summary.
