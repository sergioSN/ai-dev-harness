# Skill catalog delivery

[Design and acceptance](../specs/2026-12-31-skill-catalog-design.md)

| Task | Depends on | Files and interface | Green check |
| --- | --- | --- | --- |
| 1. Define the contract | — | This plan and its linked design | Check the scope and relative link against the existing inventory. |
| 2. Export and verify | 1 | `catalog/guidance.json`, `scripts/skill_catalog.py`, `tests/test_skill_catalog.py`. Emit JSON or check standard input with `--check --revision`. Share the reserved-name rule in `scripts/skill_bundle.py`. | Exercise C1–C2 with disposable Git fixtures and rerun the bundle tests. |
| 3. Expose the workflow | 2 | `Makefile`, `tests/test_make.py`, `README.md`, `README.es.md`, `NOTES.md`, `NOTAS.md`, `docs/codex.md`, `docs/codex.es.md`, `docs/skill-catalog.md`, `docs/skill-catalog.es.md`, `THIRD_PARTY_NOTICES.md`. Add `catalog` and `catalog-check`. | Exercise C3–C4 through Make, walk H1–H3 and run the offline contribution checks. |

Use only local fixtures. Review the exact diff after each task. The new
commands are optional. No migration, deployment or change to an existing
profile is required. To roll back, stop exporting, retain the last trusted
snapshot with its pin and revert the tasks in reverse order.
