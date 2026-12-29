# Evaluar el comportamiento de las skills sin ampliar CI

## Problema

El arranque de Codex Cloud puede verificar los archivos instalados aunque la
sesión no haya descubierto ni seguido la skill. Una prueba de producto en
verde no demuestra por sí sola el uso del harness.

## Alcance

- **Sí:** tres casos de `ship-change`, plantilla de observación manual y
  evaluación determinista local de observaciones; documentación bilingüe.
- **No:** nuevas sesiones de agentes, coste, CI, despliegues, cambios del
  instalador o las skills, o nuevos jueces de IA.

## Diseño

El catálogo `evals/ship-change.json` fija el resultado esperado del flujo
para peticiones explícitas, implícitas y negativas. `evals/score.py` recibe
un registro humano normalizado, con evidencia mínima y revisión base/pin,
y presenta estados separados para descubrimiento, activación, lectura
previa, flujo y gate real. Nunca inspecciona el historial ni ejecuta órdenes.
La guía de Codex enlaza los casos y explica cómo reutilizar sesiones reales
ya autorizadas (comparar en iguales condiciones cuando corresponda).

## Casos límite

- La skill no se observa en una traza parcial: desconocido, nunca éxito ni
  confirmación de ausencia.
- Activación no nativa con fallback correcto: las dimensiones de proceso y
  resultado pueden pasar aunque la activación no cumpla su expectativa.
- Cambio pequeño: no exige SDD ni el uso de `ship-change`; sí las reglas
  comunes/locales y los controles reales del proyecto.
- Resultado del gate no disponible: pendiente. Error de gate: fallo.
- Evidencia incompleta, comandos no ejecutados o SHA inválido: no se da por
  verificado; el formato inválido se rechaza.

## Decisiones pendientes

| Decisión | Quién decide | Cuándo |
|---|---|---|
| Sesión real concreta y su alcance | Usuario/coordinador | Al empezar una tarea autorizada |

## Decisiones descartadas

| Opción | Por qué no |
|---|---|
| Llamar a un LLM para puntuar la sesión | Coste, privacidad y evidencia opaca |
| Añadir CI automática | El usuario quiere reutilizar sesiones y no activar gasto |
| Inferir la activación de un catálogo o test verde | No demuestra conducta |

## Cómo se sabe que está terminado

- EVAL-01: se ofrecen exactamente los tres casos acordados con expectativas
  explícitas y sin nombrar la skill en el caso implícito.
- EVAL-02: el evaluador separa hechos observados, ausencia y no observable;
  un resultado del producto en verde no oculta el fallo de proceso.
- EVAL-03: detecta un gate incompleto/fallido y entradas malformadas, sin
  ejecutar ningún comando de la observación.
- EVAL-04: las dos guías enlazan los casos y explican el uso y las limitaciones.
- Aceptación humana: una persona puede guardar sólo una evidencia redactada
  por sesión y distinguir las cinco dimensiones; las nuevas ejecuciones
  reales quedan pendientes hasta que haya tareas apropiadas autorizadas.
