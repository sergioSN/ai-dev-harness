# Check one proposed routine action

[Español](routine-policy.es.md) · [Example input](routine-policy.json)

From the repository root, run the offline checker with Python 3.

```sh
python3 -I -B scripts/routine_policy.py < docs/routine-policy.json
```

The example returns `{"version": 1, "decision": "allow", "reason": "within_limits"}`.
It describes one free retry of a local edit. Changing the destination to
`demo/docs` produces `deny` with reason `grant` because the project only
allows edits to `demo/src`. The checker never performs the action.

## Contract v1

The host assembles one UTF-8 JSON object of at most 65,536 bytes. All fields
in the example are required. Duplicate keys, additional fields, unsupported
versions, invalid types and negative counters fail closed. Use integers for
cents and retry counts, booleans for `retry` and `stop`.

`routine` and `project` are independent ceilings. Both must match the
`action.project_id` and explicitly grant the operation at its exact
destination. The mode only sets an upper bound. Each row includes earlier
capabilities subject to their own grants.

| Mode | Additional operation | Meaning |
| --- | --- | --- |
| inspect | read | Observe a resource |
| plan | plan | Propose a change without writing |
| workspace | edit | Change isolated working files |
| publish | open_pr | Propose opening a PR for an existing branch |

An empty `allow` object grants nothing. A PR grant covers no push, merge,
deployment, purchase, database write or message. Those operations are
unsupported even in publish mode. No shell or model interface exists.

Project IDs and operation names match `[a-z0-9][a-z0-9_-]*`. Destinations
are opaque IDs with one or more such segments joined by slashes. The host
binds each ID to a single resource within its project. Grants are exact.
Each `exclude` entry vetoes the named destination and its descendants in
either scope. For example, excluding `demo` blocks `demo/src`, while
excluding `dem` does not.

## Stop conditions

In each scope, `stop: true` vetoes the action. The cumulative checks are

- `spent_cents + cost_bound_cents <= budget_cents`
- `retries + (1 if retry else 0) <= max_retries`

Use one currency and accounting window for all values. A finite budget is
mandatory in v1. Zero permits only a proven free action. Use `null` for an
unknown upper bound, including downstream effects such as CI. This always
denies the action. The first attempt adds no retry. An exhausted retry
allowance still permits a distinct initial action within the other limits.

Exit 0 means the supplied facts passed. Exit 1 reports the first denial
(`unsupported`, `unknown_cost`, `stopped`, `project`, `mode`, `excluded`,
`grant`, `budget` or `retries`). Exit 2 reports `deny` with `invalid`.
Treat missing output, unexpected results and all nonzero exits as stops.

## Host responsibilities

An allow result is a calculation over supplied facts. The checker cannot
authenticate policy, discover effects, prove a cost estimate, isolate an
agent, or reserve funds. Never let the requesting agent supply its own
limits or counters. The host must verify authority, bind destinations,
enforce isolation and separately authorize every real effect. Stop on
revocation, stale state, an uncertain previous outcome or an unmapped
resource. Include outstanding reservations and failed attempts, reserve
atomically before acting and reconcile across restarts. Replaying identical
input gives the same answer without consuming any budget.

[Inspect a private Git snapshot offline](routine-reader.md)
