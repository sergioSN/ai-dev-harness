# Operating notes

[Español](NOTAS.md) · [Setup and usage](README.md) · [Codex guide](docs/codex.md)

This guide explains how the OpenCode v2 configuration works and how to diagnose the problems that prompted these checks.

## Linked configuration

`make link` creates five symlinks under `~/.config/opencode/` pointing back to this checkout. Check the active paths with `opencode debug paths` and inspect the links with `bash scripts/link.sh --check`.

| Repository path | Destination in the profile | Purpose |
| --- | --- | --- |
| `opencode.jsonc` | `opencode.jsonc` | Plugins and MCP servers |
| `AGENTS.md` | `AGENTS.md` | Global instructions |
| `agents/` | `agents/` | Agent profiles |
| `skills/` | `skills/` | Skills |
| `commands/` | `commands/` | Slash commands |

Keep `service.json` outside the repository. It contains the service password in plain text. OpenCode v2 still recognizes the legacy singular `command/` directory. Use `commands/` for new files.

### Edit the configuration

Edit [opencode.jsonc](opencode.jsonc) in the checkout. Commands such as `opencode plugin add` and `opencode mcp add` can serialize the entire configuration, losing comments. A tool that replaces the symlink with a regular file also disconnects the active configuration from Git. Run `make check` to diagnose this.

- **Plugins** are code that runs in OpenCode. Declare them in the `plugins` array.
- **MCP servers** expose tools. In v2 they live under `mcp.servers` and use the `disabled` flag.
- **Skills** are Markdown instructions that the model loads as needed. OpenCode discovers standard locations and supports additional paths in `skills`.

### Make targets

| Target | Effect |
| --- | --- |
| `make setup` | Links the profile, creates the compatibility link, installs the CodeGraph CLI and runs checks. |
| `make context7` | Checks the remote Context7 MCP server. |
| `make context7-cli` | Installs the optional Context7 CLI for terminal use. |
| `make codegraph` | Installs the CodeGraph CLI. Run `codegraph init` in each project you want to index. |
| `make codegraph-snippet` | Prints the configuration CodeGraph would write. |
| `make compat` | Creates a link at the previous checkout path for older Makefiles. |
| `make upgrade` | Requests plugin updates, then checks OpenCode and OpenChamber. |
| `make doctor` | Runs `make check` and prints paths, MCP status and server instances. |

[The check script](scripts/check.sh) asks OpenCode to parse the configuration and report its active agents, skills, plugins and MCP servers. It checks permission ordering and may reload or restart a stale background service. For a read-only check of installed files, see [project diagnostics](docs/codex.md#project-diagnostics).

The Desktop launcher writes a single shared file at `%USERPROFILE%\.local\bin\openchamber-desktop-wsl.bat`. Its `PROJECT_DIR` belongs to the most recent `make openchamber-desktop` invocation.

## Project rules and reviews

The agent reads the project's `AGENTS.md` and checks files such as `Makefile` and `package.json` before choosing commands. For example, `make test` and `npm run test:unit` may run different suites. Keep branch policy, deployment constraints and project-specific checks in the project's instructions.

The [ship-change workflow](skills/ship-change/SKILL.md) includes six checks drawn from earlier reviews.

1. Give each deferred finding a task or record why it was declined.
2. Check outstanding risks before starting the next task.
3. Treat documentation that contradicts project instructions as a defect.
4. Reproduce the failure before relying on a passing regression test.
5. Support size and performance claims with measurements.
6. Record questions for the product owner separately in the progress log.

## Updates

The web and desktop launchers run [upgrade.sh](scripts/upgrade.sh) before startup unless you set `SKIP_UPGRADE=1`. By default the script checks at most once every 24 hours. An unavailable registry or a permissions error produces a warning and lets startup continue.

The updater avoids automatic major upgrades because a change to the Desktop bridge can break its connection to the WSL server. It checks OpenCode tags to avoid downgrading an installed v2 build when GitHub's latest stable release still points at v1. The Web UI is installed under the configured npm prefix, normally `~/.local`. Using a different global prefix can leave two installations on your path.

```sh
bash scripts/upgrade.sh --check --force  # Report available versions without installing
make upgrade                            # Update plugins and run the normal version check
make upgrade UPGRADE_FLAGS=--force       # Ignore the cooldown
make upgrade UPGRADE_FLAGS="--force --allow-major" # Allow a major change after review
```

Use the script directly for a preview. The Make target calls `opencode plugin update` before passing flags to the script. Even a preview restarts the 24-hour cooldown. Use `--force` if you want to update immediately after reviewing the result. Add `--allow-major` only if you accept a major upgrade.

## Eight OpenCode troubleshooting rules

### 1. Check where skills are loaded

`make link` exposes [skills/](skills/) at `~/.config/opencode/skills`. Each skill has a tracked directory and a `SKILL.md` with a description. The checks verify the required IDs. Personal skills under `~/.agents/skills/` may also appear in the catalog.

Run `make catalog` in a trusted harness checkout to compare [skill choices](docs/skill-catalog.md).
Use `make catalog-check` with a reviewed revision to validate a saved copy.
Confirm visibility separately in the connected OpenCode runtime.

The [Matt Pocock catalog](https://github.com/mattpocock/skills) offers additional skills such as `improve-codebase-architecture`, `triage` and `retro`. [Impeccable](https://github.com/pbakaus/impeccable) helps refine an existing UI and keep it consistent. These catalogs are optional. The local skills suffice for `make setup`, `make check` and `/ship`.

#### Hallmark

[Hallmark 2.0.0](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark) (MIT) is one optional skill for visual direction.
Its [50 themes](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/themes) are references within `skills/hallmark/`.
In Codex or OpenCode, opt in per project and confirm `hallmark` is visible
before requesting it. The [evaluation catalog](evals/catalog.json) pins the source
without installing it. Follow project and harness rules and preserve
`DESIGN.md`. Existing products require an explicit request for each audit
or redesign. An audit only reports findings.

| Case | Synthetic request after opt-in | Expected selection |
|---|---|---|
| `new-page` | Design a new page for a seed library. | `hallmark` |
| `audit` | Hallmark, audit the seed list without edits. | `hallmark audit` |
| `redesign` | Hallmark, redesign the list and keep its filters. | `hallmark redesign` |
| `small-edit` | Fix a typo in an existing button. | `none` |

These are expectations. Check actual selection separately. Keep hooks,
Together, Inspo and asset downloads off. Image generation can send prompts
externally, theme tools can fetch images and browser capture can load
remote content. Check image and font rights separately before reuse.

Optional `scripts/sloplint.mjs` can write reports. Only consider a reviewed,
isolated offline run on synthetic input with disposable storage, no credentials,
rendering or URLs. No automatic checks. Record `not_run` for a skipped check,
`unknown` for missing evidence and `pass` only after verified success.

### 2. Keep the CodeGraph configuration in Git

Running `codegraph install` may replace the symlink at `~/.config/opencode/opencode.jsonc`. The older snippet also used the v1 keys `mcp` and `enabled`. Inspect what your version generates with `make codegraph-snippet`. The harness installs only the CLI and keeps a v2 declaration in `mcp.servers`.

### 3. Check the background service

`opencode mcp list`, `opencode plugin list` and `opencode debug agents` query a background service with a snapshot of the configuration. Files on disk can be newer than that snapshot.

- A service starting on demand can briefly return an empty catalog. Wait a few seconds and check again.
- If only built-in agents appear and MCP servers are missing, try `opencode reload`.
- If the catalog stays empty after a reload, check the service process and restart the affected instance. Use `make check` to inspect what OpenCode sees.

### 4. Use the right server check

OpenChamber has a `/health` endpoint. OpenCode can return the web application HTML at the same path. The [OpenCode launcher](scripts/opencode-serve.sh) waits for the server to report its password. The API requires authentication and otherwise returns HTTP 401.

`opencode pair` creates short-lived, single-use links to the background service. That pairing does not select a specific `PROJECT`.

### 5. Verify session directories before cleanup

The `directory` field in `opencode session list --format json` can contain a mix of a Linux path and a Windows UNC path. Compare canonical paths for equality. Substring matches can select sessions from another worktree. Windows and WSL maintain separate session stores with different IDs. See [session copies](#copy-sessions-between-wsl-and-windows).

### 6. Parse JSON structurally

[check-perms.py](scripts/check-perms.py) reads JSON with Python and checks permissions within each agent's list. Removing spaces changes the pattern `"git *"`. Searching an entire JSON blob can mix rules from two agents. Byte offsets also differ from character offsets for accented text.

In shell messages, escape literal backticks inside double quotes or use single quotes to avoid accidental command substitution.

### 7. Check the non-interactive WSL path

A non-interactive shell may omit `~/.local/bin` and `~/.opencode/bin`. The Makefile sets its own `PATH` and npm prefix. The Windows Desktop launcher also sets `OPENCODE_BINARY` explicitly because the WSL command may skip `~/.bashrc`. Verify that path if Desktop reports `Unable to locate the opencode CLI on PATH`.

### 8. Put the specific permission last

OpenCode applies the last matching permission. The [reviewer](agents/reviewer.md) denies shell commands first, then allows two exact diff queries. A broad `git *` rule would also allow changes to the index and branches. The first exception below disables automatic index refresh when only a file's timestamp has changed.

```yaml
- action: shell
  resource: "*"
  effect: deny
- action: shell
  resource: "git --no-pager -c diff.autoRefreshIndex=false diff --no-ext-diff --no-textconv"
  effect: allow
```

Reversing the rules blocks `git diff` too. A broad read allowance at the end could override OpenCode's protection for `.env` files. The reviewer keeps the default read protections.

## OpenCode setup guide

### OpenCode and OpenChamber

Use WSL, Linux or macOS with GNU tools. You'll need **OpenCode v2** on your `PATH`, Bash, Make, Git, Python 3, Node.js and npm. Review [the configuration](opencode.jsonc) and [the five paths it links](NOTES.md#linked-configuration) before running setup. It changes your global OpenCode profile under `~/.config/opencode/`.

> **Claude Code.** The configuration pins `@openchamber/opencode-claude@1.4.1`. The [npm deprecation notice](https://www.npmjs.com/package/@openchamber/opencode-claude) reports native Claude Code support in OpenCode 2.2.3 and later. Check your OpenCode version and provider settings before using the integration.

```sh
git clone https://github.com/sergioSN/ai-dev-harness.git
cd ai-dev-harness
mkdir -p "$HOME/projects"  # Parent of the compatibility link
make setup                 # Link the configuration, install CodeGraph and check OpenCode
make check                 # Repeat the check against the running service
```

Keep the checkout in a stable location. Older project Makefiles may look for it at `~/projects/_openchamber`. The `compat` step creates a link there if the path is available. See [operating notes](NOTES.md) for what each target changes.

To use OpenChamber, install its web UI with `npm --prefix ~/.local i -g @openchamber/web`. The desktop launcher also needs WSL and OpenChamber Desktop installed on **Windows**. OpenCode agents work independently of these optional launchers.

## Launch OpenCode and OpenChamber

Set `PROJECT` to an existing project directory. Run the desired command from the harness checkout.

```sh
make opencode            PROJECT="$PROJECT"  # Terminal UI
make opencode-web        PROJECT="$PROJECT"  # OpenCode web UI on port 4096
make openchamber-web     PROJECT="$PROJECT"  # OpenChamber web UI on port 3001
make status                                  # List running servers
make stop                                    # Stop both servers
```

**Save your work in every OpenChamber Desktop window before launching from WSL.** The Windows launcher force-closes existing OpenChamber processes. Check that WSL can find `cmd.exe` and pass your current `PATH` to Make so the launcher can reach it.

```sh
command -v cmd.exe && make openchamber-desktop PROJECT="$PROJECT" PATH="$PATH"
```

The `desktop` and `web` aliases also require `PROJECT`. The web and desktop launchers check for updates on startup. Add `SKIP_UPGRADE=1` to skip the check.

**Keep the password printed by `make opencode-web` private.** The OpenCode server requires authentication. A browser without the password may show a blank page because the API returns HTTP 401.

<a name="sincronizar-copias-de-sesiones-wslwindows"></a>

### Copy sessions between WSL and Windows

Run these commands from Ubuntu on WSL with OpenCode v2 and its local service available on both systems. You'll need Python 3, WSL interoperability, Windows PowerShell and `wslpath`. Start with the preview.

```sh
make sync-sessions                    # Preview both directions
make sync-sessions APPLY=1            # Copy in both directions
make sync-sessions APPLY=1 DIRECTION=wsl-to-windows
make sync-sessions APPLY=1 DIRECTION=windows-to-wsl
```

The tool reads full exports through the local HTTP APIs. A PowerShell bridge reaches Windows from WSL. It imports parents before children and assigns each new copy its own deterministic ID. Repeated runs skip existing copies. It never overwrites a session or propagates deletions. If both the source and its last copy have changed, it records a conflict and leaves that version alone. Copies do not travel back as new source sessions.

The tool verifies existing directories and uses `wslpath` to translate Linux paths, WSL UNC paths and mounted drives. It skips any location it cannot map and validate. Arbitrary project root mappings are unsupported.

The private manifest at `~/.local/state/opencode/session-sync.json` stores IDs and SHA-256 hashes of exports. It excludes messages. The preview imports nothing and writes no manifest. Avoid concurrent runs. Error reports exclude conversation bodies and credentials.

Transfers to Windows use a private temporary JSON file in WSL to stay within the Windows argument limit. The request normally removes the file when it closes. An abrupt termination can leave it in the temporary directory. Service connection details come from `~/.local/state/opencode/service.json` and the equivalent Windows profile file. Sessions stay between the two local services. The tool does not send them to RuleSync or any external service.

## Troubleshooting

<a name="codex-local-y-codex-cloud-1"></a>

### Troubleshoot Codex

If a skill or agent is missing, run the [profile verification](docs/codex.md#project-diagnostics). Open a fresh local session after installation. In Cloud, inspect the task's available agents and follow the [startup steps](docs/codex.md#start-each-codex-cloud-task) when a skill is missing from the catalog.

<a name="opencode-y-openchamber-1"></a>

### Troubleshoot OpenCode and OpenChamber

Run `make check` to see what the OpenCode service has loaded.

| Symptom | What to check |
| --- | --- |
| OpenCode web shows a blank page | Use the password printed by the launcher. |
| `openchamber: not found` | Check the launcher's `PATH` and npm installation prefix. |
| `Unable to locate the opencode CLI` | Check `OPENCODE_BINARY` in the Desktop launcher. |
| Desktop shows no WSL sessions | Check whether it started its own Windows server. |
| `[ipc] rejected ... from non-local origin` | Check that Desktop loaded its bundled UI. |
| The UI and server versions differ | Review [upgrade behavior](NOTES.md#updates) and check both installations before allowing a major upgrade. |

Inspect the last 30 log lines from Windows PowerShell.

```sh
wsl -d Ubuntu -e tail -n 30 /tmp/openchamber-serve.log
wsl -d Ubuntu -e tail -n 30 /tmp/opencode-serve/4096.log
```
