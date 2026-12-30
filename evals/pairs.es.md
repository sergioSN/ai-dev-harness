# ¿Ayudó la skill opcional?

[English](pairs.md) · [Comprobaciones de conducta](README.md)

Usa dos observaciones ya autorizadas de la misma tarea sintética. Una respuesta
correcta dice poco sobre la selección de la skill o el uso de su validador.
Esta herramienta puntúa cada aspecto por separado. Lee JSON de la entrada
estándar (máximo 64 KiB) y el [catálogo](catalog.json) local. No instala
skills, ejecuta scripts del catálogo, llama a modelos ni concede permisos.

## Prueba los ejemplos desde la raíz del repositorio

```sh
python3 -B evals/pairs.py --catalog < evals/catalog.json
python3 -B evals/pairs.py < evals/examples/embed.json
python3 -B evals/pairs.py < evals/examples/no-trigger.json
```

- [embed](examples/embed.json) pide un panel con un marco a juego. El control
  local exige exactamente container y frameId iguales a "panel" y src igual
  a "https://example.invalid". El marco de referencia no coincide. La skill
  debe activarse y superar el validador. Se espera improved.
- [no-trigger](examples/no-trigger.json) pide la suma de 3 y 4 en un único
  campo entero llamado total. Se espera unchanged. Ninguna observación debe
  mostrar activación ni ejecución del validador.

Los ejemplos originales simulan eventos. Las comprobaciones solo cubren estos
resúmenes de salida y no certifican compatibilidad con todo el SDK. Las
[evaluaciones públicas de ONLYOFFICE](https://github.com/ONLYOFFICE/agent-skills/tree/e6a51158467dfe1e330a7a69e238982cb9e612b1/evals)
inspiraron la comparación.

## Registra la evidencia en local

1. Mantén el mismo cliente (incluye modelo y ajustes en una etiqueta neutra),
   tarea, SHA del proyecto, revisión del arnés y protecciones. Usa null para la
   skill opcional ausente y su SHA del catálogo para la otra observación.
   Descarta sesiones no comparables. Nunca desactives controles obligatorios ni
   instales nada para comparar.
2. Sigue exactamente los campos del ejemplo. Conserva solo la salida sintética
   y descripciones breves de evidencia. Nunca subas datos de sesiones. Marca la
   activación nativa con yes si observaste la selección, no si confirmaste la
   ausencia y unknown si falta evidencia. Tener archivos o leerlos a mano no
   acredita activación.
3. Exige evidencia del validador indicado sobre el mismo artefacto. Registra
   pass para código de salida cero o fail para otro entero. Vincula el evento
   al resumen de salida con el SHA-256 hexadecimal de la expresión de Python
   `json.dumps(output, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()`.
   Usa not_run si confirmaste la omisión o unknown si hay dudas, ambos con
   exit_code y output_sha256 a null. Usa null si falta la salida. El hash
   detecta discrepancias del resumen. La revisión debe comprobar el evento real.

Los códigos de salida son pass (0), fail (1), entrada inválida (2) y pending (3).
El fallo prevalece sobre lo pendiente. Una referencia incorrecta permite comparar,
pero la falta de evidencia impide aprobar. Delta solo compara la salida y puede
ser improved, regressed, unchanged o unknown. No demuestra causalidad.
Mantén independientes los controles obligatorios y los
[límites de las rutinas](../docs/routine-policy.es.md).

## Adopción separada

Cada clave del catálogo identifica una skill. Se exigen project_type, source
HTTPS de GitHub, revision con el SHA completo en minúsculas, license
(Apache-2.0, MIT o BSD-3-Clause), scope project-opt-in, solo el permiso
read-synthetic-output y un validador en skills/&lt;clave&gt;/scripts/ con extensión
.mjs o .py. Las entradas de plugins y [Hallmark](../NOTAS.md#hallmark) son solo inventario. Un nuevo caso requiere
código revisado. Validar el esquema no verifica la procedencia ni impone aislamiento.

Antes de un piloto independiente, revisa origen, revisión, licencia, versión
del SDK y permisos efectivos del validador. Obtén autorización explícita para
un solo proyecto compatible. Conserva los perfiles globales, las revisiones
compartidas y Cloud. Revisa activaciones indebidas y regresiones antes de
ampliar el uso. Para volver atrás, revierte la adhesión de ese proyecto.
