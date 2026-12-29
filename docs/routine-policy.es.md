# Comprobar una acción propuesta por una rutina

[English](routine-policy.md) · [Entrada de ejemplo](routine-policy.json)

Desde la raíz del repositorio, ejecuta el verificador local con Python 3.

```sh
python3 -I -B scripts/routine_policy.py < docs/routine-policy.json
```

El ejemplo devuelve `{"version": 1, "decision": "allow", "reason": "within_limits"}`.
Representa un reintento gratuito de edición local. Al cambiar el destino a
`demo/docs`, devuelve `deny` con motivo `grant` porque el proyecto solo
permite editar `demo/src`. El verificador nunca realiza la acción.

## Contrato v1

El sistema anfitrión construye un objeto JSON UTF-8 de hasta 65 536 bytes.
Todos los campos del ejemplo son obligatorios. Las claves duplicadas,
campos extra, versiones incompatibles, tipos incorrectos y contadores
negativos se rechazan. Usa enteros para céntimos y reintentos y valores
booleanos para `retry` y `stop`.

`routine` y `project` fijan límites independientes. Ambos deben coincidir
con `action.project_id` y permitir expresamente la operación en el destino
exacto. El modo solo fija un límite superior. Cada fila incluye las capacidades
anteriores sujetas a sus propios permisos.

| Modo | Operación adicional | Significado |
| --- | --- | --- |
| inspect | read | Consultar un recurso |
| plan | plan | Proponer un cambio sin escribir |
| workspace | edit | Editar archivos de trabajo aislados |
| publish | open_pr | Proponer abrir una PR desde una rama existente |

Un objeto `allow` vacío no concede nada. Abrir una PR no autoriza push,
fusión, despliegue, compra, escritura en bases de datos ni envío de mensajes.
Estas operaciones quedan fuera de todos los modos. No hay interfaz de
ejecución de comandos ni de modelos.

Los identificadores de proyecto y operación siguen `[a-z0-9][a-z0-9_-]*`.
Los destinos son identificadores opacos de uno o más segmentos de ese
formato separados por barras. El anfitrión vincula cada ID a un único recurso
del proyecto. Los permisos son exactos. Cada entrada de `exclude` en
cualquiera de los ámbitos veta el destino y sus descendientes. Por ejemplo,
excluir `demo` bloquea `demo/src`. Excluir `dem` lo deja intacto.

## Condiciones de parada

En cualquiera de los ámbitos, `stop: true` veta la acción. En ambos se exige

- `spent_cents + cost_bound_cents <= budget_cents`
- `retries + (1 si retry, 0 en otro caso) <= max_retries`

Usa la misma moneda y periodo contable. La versión 1 requiere presupuesto
finito. Cero solo permite acciones de coste cero demostrado. Indica `null`
si se desconoce la cota superior, incluidos efectos indirectos como CI.
Esto siempre deniega la acción. El primer intento no consume reintentos.
Agotarlos permite todavía una primera acción distinta dentro de los demás límites.

El código 0 indica que los datos aportados cumplen los límites. El 1 informa
del primer motivo de denegación (`unsupported`, `unknown_cost`, `stopped`,
`project`, `mode`, `excluded`, `grant`, `budget` o `retries`). El 2 devuelve
`deny` con `invalid`. Detente ante una salida ausente, inesperada o con
código distinto de cero.

## Responsabilidades del anfitrión

El resultado expresa un cálculo sobre los datos declarados. El verificador
no autentica políticas, descubre efectos, demuestra costes, aísla al agente
ni reserva fondos. El agente solicitante nunca debe fijar sus propios límites
o contadores. El anfitrión debe comprobar la autoridad, vincular destinos,
aislar el trabajo y autorizar cada efecto real por separado. Debe detenerse
ante revocación, estado obsoleto, resultado anterior incierto o recurso sin
correspondencia. Debe incluir reservas pendientes e intentos fallidos,
reservar de forma atómica antes de actuar y conciliar tras reinicios.
Repetir la misma entrada devuelve el mismo resultado sin consumir presupuesto.

[Inspeccionar una copia Git privada sin conexión](routine-reader.es.md)
