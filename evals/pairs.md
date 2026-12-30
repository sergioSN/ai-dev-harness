# Did the optional skill help?

[Español](pairs.es.md) · [Behavior checks](README.md)

Use two existing, authorized observations of the same synthetic task. A correct
answer alone tells you little about skill selection or validator use. This CLI
scores each separately. It reads JSON from stdin (64 KiB maximum) and the
local [catalog](catalog.json). It never installs skills, runs catalog scripts,
calls a model or grants permissions.

## Try the examples from the repository root

```sh
python3 -B evals/pairs.py --catalog < evals/catalog.json
python3 -B evals/pairs.py < evals/examples/embed.json
python3 -B evals/pairs.py < evals/examples/no-trigger.json
```

- [embed](examples/embed.json) asks for a panel with a matching frame.
  The local check requires exactly container and frameId equal to "panel"
  and src equal to "https://example.invalid". The baseline misses the frame
  match. The candidate must activate and pass its validator. Expect improved.
- [no-trigger](examples/no-trigger.json) asks for the sum of 3 and 4 as a
  single integer field called total. Expect unchanged. Neither observation
  should show activation or validator execution.

These original examples simulate events. The output checks cover only these
projections, not full SDK compatibility. The public
[ONLYOFFICE evaluations](https://github.com/ONLYOFFICE/agent-skills/tree/e6a51158467dfe1e330a7a69e238982cb9e612b1/evals)
inspired the comparison.

## Record evidence locally

1. Keep the same client (include model and settings in a neutral label), task,
   project SHA, harness revision and safeguards. Use null for the absent
   optional skill and its catalog SHA for the other observation. Skip unmatched
   sessions. Never disable required checks or install anything for a comparison.
2. Follow the example fields exactly. Keep only synthetic output and short
   evidence descriptions. Never commit session data. Record native activation
   as yes only for observed selection, no for confirmed absence and unknown
   for incomplete evidence. File presence and manual reading do not prove it.
3. For the named validator, require a matching observed exit on the same
   artifact. Record pass for zero or fail for a nonzero integer. Bind that
   observation to its output projection with the hex SHA-256 of Python
   `json.dumps(output, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()`.
   Use not_run for a confirmed omission or unknown when uncertain, both with
   null exit_code and output_sha256. Use null for missing output. The digest
   detects mismatched projections. A reviewer must verify the underlying event.

Exit codes are pass (0), fail (1), invalid input (2) and pending (3).
Failure overrides pending. A wrong baseline output is useful for comparison,
but missing evidence cannot pass. Delta compares output alone and may be
improved, regressed, unchanged or unknown. It establishes no causality.
Keep required gates and [routine limits](../docs/routine-policy.md) independent.

## Separate rollout

Catalog keys identify skills. Each entry requires a project_type, HTTPS GitHub
source, full lowercase commit revision, license (Apache-2.0, MIT or BSD-3-Clause),
project-opt-in scope, only read-synthetic-output permission and a validator
under skills/&lt;key&gt;/scripts/ ending in .mjs or .py. The plugin and [Hallmark](../NOTES.md#hallmark) entries are
inventory only. New cases require reviewed code. Schema checks cannot verify
provenance or enforce a sandbox.

Before a separate pilot, review the source, revision, license, SDK version and
actual validator permissions. Obtain explicit approval for one matching project.
Leave global profiles, shared pins and Cloud unchanged. Review false triggers
and regressions before expanding. Roll back by reverting that project's opt-in.
