# One optional skill for one project

[Español](skill-bundle.es.md) · [Core setup](codex.md)

Keep the six core skills and their revision unchanged. Review the full source,
license, references and automatic invocation rules before opting in. Markdown
can instruct agents. A digest only binds bytes to a separately trusted review.

`mode=original` is a manifest label. It proves neither provenance nor
completeness or licensing and grants no permissions. The reviewer confirms
source and digest independently. Use LF headers with only `name` and
`description` in that order and simple text as in the example.

Before applying, check global and native client catalogs for the name. Stop
if unavailable or another copy exists. `--catalog-checked` attests to this
manual review. The script never scans the user profile or proves discovery.
It checks both project roots and rejects links, unsupported headers and
noncanonical names, including an identical copy in the other scope.

## Prepare outside the project

Use the [example manifest](writing-for-agents.json) for the MIT
[writing guide](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/writing-for-agents).
From a verified offline copy, place that complete directory at
`$BUNDLE/payload`, add the repository LICENSE inside payload and copy the
manifest unchanged as `$BUNDLE/manifest.json`. Keep the approval digest
outside the bundle. No other files. Use absolute physical paths.

Version 1 requires the exact example fields, one name, HTTPS GitHub source,
full lowercase commit, license (MIT, Apache-2.0 or BSD-3-Clause) and each
file's SHA-256. Use original only for complete upstream content. Give an
alternative a distinct name, its own source and the alternative label.
Only regular UTF-8 files up to 256 KiB each, 16 payload files maximum.
Include LICENSE, SKILL.md with LF front matter (name then one-line description),
optional uppercase Markdown references and optional display-only
agents/openai.yaml as in the example. No executable bits, links or scripts.

## Local or Cloud setup

Set TOOL to the reviewed scripts/skill_bundle.py in a prepared harness checkout
with its sibling modules, BUNDLE to the approved directory and PROJECT to the
exclusive project root. Keep the existing core install and checks. Run the
preview first. Only after approval add apply and verify to the Install script.

```sh
set -eu
digest=938942b15bab94541cdfb7a508e255a28a5b6de77057111d46b7396bcfd4875a
make bundle PROJECT="$PROJECT" BUNDLE="$BUNDLE" SKILL=writing-for-agents DIGEST="$digest" RUNTIME="$RUNTIME"
make bundle PROJECT="$PROJECT" BUNDLE="$BUNDLE" SKILL=writing-for-agents DIGEST="$digest" RUNTIME="$RUNTIME" APPLY=1 CATALOG_CHECKED=1
make bundle-verify PROJECT="$PROJECT" BUNDLE="$BUNDLE" SKILL=writing-for-agents DIGEST="$digest" RUNTIME="$RUNTIME"
```

Run the commands above from the reviewed harness checkout or, without Make, use this alternative with the same digest.

```sh
check_skill() {
  python3 -B "$TOOL" "$BUNDLE" writing-for-agents "$digest" --project "$PROJECT" --runtime "$RUNTIME" "$@"
}
check_skill
check_skill --apply --catalog-checked
check_skill --verify
```

Set RUNTIME before running the example. Use `codex` for `.agents/skills/` or
`opencode` for `.opencode/skills/`, including OpenChamber.
Omit the project and flags for inventory only. Apply stages a new directory
then renames it under the selected directory. Identical content is a no-op. A
conflict or failed verification exits 2. Use a trusted single writer. After
interruption inspect the destination before retrying. To undo, move only a
newly installed directory outside discovery after verifying unchanged bytes.
Never remove a pre-existing copy.

If required, the Cloud owner chooses **Save and publish** and checks a fresh
snapshot. Confirm the name in the intended client's live catalog. OpenChamber
uses its connected OpenCode runtime. If absent, leave discovery pending and
check that runtime's project paths. No automatic second copy. Record activation
only from observed selection. A project directory can be visible across clients,
so use separate workspaces for different opt-ins.

Prefer the existing Pocock adaptations. Defer retro until its session access
is reviewed. [Hallmark and Impeccable](../NOTES.md#hallmark) remain separate
candidates for new pages and UI refinement respectively. Never strip their
scripts and label the result original.
