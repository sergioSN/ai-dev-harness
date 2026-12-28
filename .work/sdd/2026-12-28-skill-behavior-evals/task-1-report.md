# Task 1 — done: evaluación local de conducta

Commit local probado: `4e2320bf24741e0cc8918cbda7d71223310588b6`.
Diff de autorrevisión (sin contexto, tras leer el diff completo): `review-2fc102b0b38821e7d36a834b25404d8d586189f7..4e2320bf24741e0cc8918cbda7d71223310588b6.diff`.

## Resultado

- EVAL-01: tres casos identificados; prueba `test_exact_cases`.
- EVAL-02: prueba de los tres casos, fallo de activación con gate verde,
  traza incompleta, sobreactivación en control negativo y lectura tardía.
- EVAL-03: gates pendientes/fallidos, registros inválidos y cuatro códigos
  del CLI; test sintético sin agente, dependencias o llamadas a modelos.
- EVAL-04: ambas guías enlazan la documentación; validación del bloque JSON
  del ejemplo con el CLI produjo exactamente dos fallos y tres pases.

## Evidencia

- Rojo: un evaluador inicial que devolvía todo verde fue rechazado por 12
  aserciones; el CLI aún faltaba. Verde: `python3 -B evals/test_score.py`,
  9 pruebas, código 0.
- `for t in tests/test-*.sh; do bash "$t"; done` (cada salida verificada): 10 scripts, código 0.
- `python3 -B -m unittest discover -s tests -p 'test_*.py'`:
  57 pruebas, código 0. `make -n help`: código 0.
- No se ejecutó el caso contra un agente real: deberá recogerse evidencia
  cuando haya una sesión autorizada apropiada. La prueba de una observación
  sintética no demuestra uso de skills en un cliente real.

## Mantenimiento de dependencias (28-12-2026)

Sin manifiestos npm/Python ni lockfiles en el harness; el nuevo evaluador
usa exclusivamente stdlib (Python 3.12.16 observado). Se revisaron las
referencias de configuraciones/Makefile y CI, sin instalar nada ni modificar
sus versiones: plugin `@openchamber/opencode-claude` 1.4.1 (registry latest
1.7.0), CodeGraph sin pin (1.6.7), `@openchamber/web` sin pin (2.12.1),
`opencode-ai` latest 1.19.6 (no representa necesariamente prereleases),
`actions/checkout@v4` (tags remotos hasta v6.1.0), Codex CLI en CI 0.120.0
(consulta de latest agotó tiempo), Context7 (consulta de CLI agotó tiempo).
Consulta explícita OSV de las versiones npm fijadas del plugin y CLI:
respuesta exitosa, sin avisos devueltos en esos dos pares. No es un audit
transitivo completo; versiones reales de instalaciones globales/servicios
MCP, avisos de Actions y dependencias transitivas siguen sin verificar.
No se cambia mantenimiento ni se amplía autorización por este trabajo.

## Standards

Autorrevisión: sin hallazgos bloqueantes. El evaluador no ejecuta datos de
entrada, valida las afirmaciones estructuradas y separa los ejes sin sustituir
la revisión del proyecto. No se modifican instalación, perfiles o skills.

## Spec

Autorrevisión: EVAL-01–04 conformes; los tres casos reales todavía no se han
observado (pendiente de sesiones autorizadas, no un fallo del evaluador).
Sin desviaciones de alcance. No hubo revisor independiente disponible para
esta tarea; no se presenta la autorrevisión como revisión independiente.

El SHA local identifica el diff probado. Si se publica mediante el conector
GitHub, el commit remoto puede tener otro SHA por su metadato de autoría;
se debe comprobar que su árbol coincide con el árbol local probado.
