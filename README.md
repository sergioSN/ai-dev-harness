# ai-dev-harness

[Español](README.es.md) · [Codex](docs/codex.md) · [OpenCode](NOTES.md#opencode-setup-guide)

A reusable workflow for AI coding agents to implement, test and review changes in Codex and OpenCode.

If you switch between repositories or work with several agents, you can share a review process while keeping each project's commands and constraints in its own `AGENTS.md`.

<a name="cómo-se-trabaja-con-el-arnés"></a>
<a name="whats-included"></a>
<a name="qué-contiene"></a>
<a name="opencode-and-codex-agents"></a>
<a name="agentes-de-opencode-y-codex"></a>
<a name="code-quality-and-dependencies"></a>

## How it works

- **Fix a bug.** Ask `developer` to reproduce the failure with a test, implement the fix and rerun the project's checks.
- **Review the diff.** Ask the read-only `reviewer` to look for regressions, missing tests and duplicated logic.
- **Choose by risk.** Fix simple issues directly. For everyday changes, review a short plan before editing. Use [ship-change](skills/ship-change/SKILL.md) for critical or coordinated changes. OpenCode’s `/ship` adapts to risk. Request full SDD in `/ship` or explicitly invoke `ship-change` to use it even for a typo.
- **Check a project.** [Verify the pinned profile](docs/codex.md#project-diagnostics) and preview an update before adopting it. Matching files alone cannot prove skill activation.

<a name="instalar"></a>
<a name="local-codex-and-codex-cloud"></a>
<a name="codex-local-y-codex-cloud"></a>
<a name="opencode-and-openchamber"></a>
<a name="opencode-y-openchamber"></a>

## Install

With Git, Python 3 and Bash, try the Codex adapter in an empty temporary directory. Review the checkout before running its scripts.

```sh
git clone https://github.com/sergioSN/ai-dev-harness.git
cd ai-dev-harness
profile=$(mktemp -d) || exit 1
rev=$(git rev-parse HEAD)
python3 -B scripts/install-codex.py --revision "$rev" --home "$profile" --apply
python3 -B scripts/harness.py doctor --revision "$rev" --home "$profile"
```

This checks a disposable profile with six skills and three agent roles. Your active profile stays unchanged. Choose one setup for regular use.

- [Local Codex](docs/codex.md#install-locally) or [Codex Cloud](docs/codex.md#project-files). Pin a reviewed revision and verify it in a new session.
- [OpenCode v2 and optional OpenChamber](NOTES.md#opencode-setup-guide). Review the prerequisites and [configuration](opencode.jsonc) first. `make setup` changes global links and installs tools.

<a name="check-and-update-a-project"></a>
<a name="comprobar-y-actualizar-el-arnés-de-un-proyecto"></a>
<a name="launch-opencode-and-openchamber"></a>
<a name="uso-de-los-lanzadores-de-opencode-y-openchamber"></a>
<a name="copy-sessions-between-wsl-and-windows"></a>
<a name="sincronizar-copias-de-sesiones-wslwindows"></a>
<a name="troubleshooting"></a>
<a name="si-algo-falla"></a>
<a name="optional-skills-for-other-projects"></a>
<a name="skills-opcionales-para-otros-proyectos"></a>

## Guides

[Updates](docs/codex.md#preview-the-update) · [Launchers](NOTES.md#launch-opencode-and-openchamber) · [Session copies](NOTES.md#copy-sessions-between-wsl-and-windows) · [Troubleshooting](NOTES.md#troubleshooting) · [Routine limits](docs/routine-policy.md)

**Optional skills.** The harness works without external skills. Explore [improve-codebase-architecture](https://github.com/mattpocock/skills) for architecture, [Impeccable](https://github.com/pbakaus/impeccable) for UI consistency and [Hallmark](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark) for new pages. [Design examples](NOTES.md#hallmark)

<a name="notes"></a>
<a name="notas"></a>
<a name="license"></a>
<a name="licencia"></a>
<a name="troubleshoot-codex"></a>
<a name="troubleshoot-opencode-and-openchamber"></a>
<a name="codex-local-y-codex-cloud-1"></a>
<a name="opencode-y-openchamber-1"></a>

[MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
