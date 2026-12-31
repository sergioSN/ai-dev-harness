# Notas

[English](NOTES.md) · [Guía de uso](README.es.md)

Cómo funciona el arnés por dentro, y las trampas de opencode que esquiva. El
[README](README.es.md) es lo que necesitas para usarlo; esto es para cuando algo va
mal o para cambiar algo.

## Cómo funciona

### La config se enlaza, no se copia

Cinco rutas, todas confirmadas contra la doc de v2 y con `opencode debug paths`:

| En el repo | En `~/.config/opencode/` | Qué es |
|---|---|---|
| `opencode.jsonc` | `opencode.jsonc` | plugins, skills y MCP |
| `AGENTS.md` | `AGENTS.md` | instrucciones globales |
| `agents/` | `agents/` | agents globales |
| `skills/` | `skills/` | skills globales |
| `commands/` | `commands/` | comandos `/slash` globales |

`service.json` **no** se enlaza: lleva la contraseña del service en claro. Se
queda fuera del repo, que además lo ignora en `.gitignore`.

Ojo con `commands/`: es plural. El singular `command/` todavía se lee, pero v2
recomienda el plural para ficheros nuevos.

### Editar la config

Se edita **aquí**, no en `~/.config/opencode/`.

Y un aviso que cuesta un disgusto: `opencode plugin add` y `opencode mcp add`
reescriben el fichero entero desde el JSON parseado, así que **se llevan por
delante todos los comentarios**. Para añadir un plugin o un MCP, decláralo a
mano en `opencode.jsonc`.

Si alguna vez una de esas órdenes (o `codegraph install`) sustituye el symlink
por un fichero normal, la config deja de estar en git sin quejarse. `make check`
lo detecta y dice cómo volver.

### Plugins, MCP y skills: no son la misma cosa

Es la fuente habitual de líos, así que va explícito:

- **Plugin** — código que se ejecuta dentro de opencode. Va en el array
  `plugins`.
- **MCP** — servidores de herramientas, en `mcp.servers` (en v2 cuelgan de
  `servers`, y se desactivan con `disabled`, no con `enabled`).
- **Skill** — instrucciones en markdown que el modelo carga cuando toca. Se
  descubren por rutas conocidas, o se declaran en el array `skills`.

### Qué instala cada target

| Target | Qué hace |
|---|---|
| `make setup` | `link` + `codegraph` + `compat` + `check` |
| `make context7` | Verifica el MCP remoto de context7 (no hay nada que instalar) |
| `make context7-cli` | Instala la CLI de context7 para la terminal |
| `make codegraph` | Instala el CLI de codegraph |
| `make codegraph-snippet` | Imprime el config que codegraph escribiría, sin escribir |
| `make compat` | Symlink en la ruta antigua, para los Makefiles que no han migrado |
| `make upgrade` | Actualiza plugins, opencode y openchamber |
| `make doctor` | `check` + lo que opencode ve por su cuenta |

`check.sh` no parsea el JSON a mano: pregunta a `opencode debug config`,
`opencode mcp list` y `opencode debug agents`. Si el config estuviera mal
formado, el propio opencode lo dice. Además cuenta los agents, verifica el orden
de permisos de los que llevan shell restringida, y reinicia el service si está
desfasado o muerto.

### El `.bat` de la Desktop

Se escribe en `%USERPROFILE%\.local\bin\openchamber-desktop-wsl.bat` y **es un
único fichero compartido**: el `PROJECT_DIR` que lleva grabado es el del último
`make openchamber-desktop` ejecutado, no el de todos.

### Global es el bucle; el proyecto es el detalle

El agente global **no lleva los comandos de test hardcodeados**, y a propósito.
Un mismo proyecto puede tener `make test` *y* `npm run test:unit` y no siempre
corren lo mismo; y cada proyecto tiene su stack. Así que el agente **los
descubre**: lee el `AGENTS.md` entero, mira el `Makefile` y el `package.json`, y
dice de dónde los ha sacado antes de usarlos. Si no los encuentra, lo dice en
vez de inventarlos.

Lo específico —el tour del panel, la rama `develop`, Supabase o Firebase— se
queda en el `AGENTS.md` de cada repo, que es la fuente de verdad del proyecto.

### Las seis reglas que salían de un ledger real

El SDD ya funcionaba; lo que faltaba era que nada se perdiera en el camino. Las
seis reglas de `skills/ship-change/SKILL.md` salen cada una de algo que ya se
había escapado en un `progress.md` anterior:

1. **Un hallazgo diferido siempre tiene destino** — tarea, o motivo del rechazo.
   `(deferred)` a secas es un hallazgo que se pierde.
2. **Los hazards se revisan al abrir una tarea**, no al cerrarla. Un crash
   latente arreglado tres tareas después deja el repo roto mientras tanto.
3. **Un doc que contradice al `AGENTS.md` es un bug.** Pasó de verdad: un doc
   afirmaba 64px donde el `AGENTS.md` exigía 72px, y los tests medían lo que
   decía el doc, así que los dos parecían correctos.
4. **Un test que nunca falló no es un test** — hay que verlo rojo contra el
   código viejo antes de verlo verde.
5. **Una afirmación de tamaño o rendimiento sin cifra no cuenta** — los kilobytes
   antes y después, no la palabra «optimizado».
6. **Las escalaciones a producto tienen su propia sección** en el ledger, que es
   donde se pierden por defecto.

### Actualizaciones automáticas

Los lanzadores web y de escritorio ejecutan `scripts/upgrade.sh` antes de arrancar, así que opencode
y openchamber se mantienen al día sin que tengas que acordarte. Se desactiva con
`SKIP_UPGRADE=1`. Las reglas, y el porqué de cada una:

- **No salta de versión mayor.** La Desktop y el server de WSL se comunican por
  un contrato (el bridge `isLocalSender`) que un cambio de major puede romper sin
  avisar. Cuando hay un major disponible, avisa e imprime el comando exacto, pero
  no lo aplica solo.
- **Nunca hace un downgrade.** En opencode esto es obligatorio: las v2 se publican
  como *prerelease*, así que el endpoint «latest release» de GitHub señala una
  v1 mientras el árbol de tags ya va por una v2. Confiar en ese endpoint
  **bajaría** el binario. Por eso se lee el tag más alto de la lista completa.
- **Solo comprueba una vez cada 24 h.** Preguntar al registry en cada arranque
  haría el launch lento y dependiente de la red.
- **Nunca impide el arranque.** Sin red, sin permiso o con el registro caído,
  avisa y sigue. `upgrade.sh` siempre sale con 0.

```sh
make upgrade                          # a mano, respeta el enfriamiento
bash scripts/upgrade.sh --check --force # solo informa, no instala
make upgrade UPGRADE_FLAGS=--force    # ignora el enfriamiento
make upgrade UPGRADE_FLAGS="--force --allow-major"
```

Para previsualizar, llama al script directamente. El comando `make upgrade` ejecuta primero `opencode plugin update`. La vista previa también reinicia la espera de 24 horas. Usa `--force` para actualizar justo después de revisar el resultado y añade `--allow-major` solo si aceptas un cambio de versión mayor.

> A openchamber se le habla con `npm --prefix ~/.local`, no con `npm i -g` a
> secas: un `npm i -g` mal dirigido deja **dos copias** instaladas y el symlink
> apuntando a la vieja.

## Ocho reglas operativas

### 1. Las skills del arnés viven en `skills/`

`make link` enlaza `skills/` con `~/.config/opencode/skills`, una ruta global que
OpenCode V2 descubre automáticamente. Por eso los skills propios no necesitan
una ruta externa en el array `skills` de `opencode.jsonc`.

Cada skill que forma parte del contrato del arnés tiene un directorio versionado
y un `SKILL.md` con `description`; `scripts/check.sh` verifica los IDs requeridos.
Los skills personales adicionales pueden descubrirse desde `~/.agents/skills`,
pero no se convierten por eso en dependencias de `make setup`.

### Catálogos opcionales

Ejecuta `make catalog` en una copia de confianza del arnés para comparar
[cuándo usar cada skill](docs/skill-catalog.es.md). Usa `make catalog-check`
con una revisión aprobada para validar una copia guardada. Comprueba la
visibilidad por separado en el entorno de OpenCode conectado.

El README recomienda [Matt Pocock](https://github.com/mattpocock/skills) para
capacidades adicionales (por ejemplo `improve-codebase-architecture`, `triage`
y `retro`) e [Impeccable](https://github.com/pbakaus/impeccable) para pulir
la interfaz y mantener su coherencia. La recomendación no es un requisito del arnés: `make setup`, `make check` y
`/ship` funcionan con las skills versionadas localmente. Además, las prácticas
seleccionadas de Matt Pocock ya están adaptadas como skills locales; no se
necesita instalar otra copia para completar el flujo SDD.

#### Hallmark

[Hallmark 2.0.0](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark) (MIT) es una sola skill opcional de dirección visual.
Sus [50 temas](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/themes) son referencias dentro de `skills/hallmark/`.
En Codex u OpenCode, habilítala solo por proyecto y comprueba que `hallmark`
esté visible antes de pedirla. El [catálogo de evaluación](evals/catalog.json) fija la
revisión sin instalarla. Respeta las reglas del proyecto y del arnés y conserva
`DESIGN.md`. Cada auditoría o rediseño de un producto existente requiere
una petición expresa. La auditoría solo informa de los hallazgos.

| Caso | Petición ficticia tras habilitarla | Selección esperada |
|---|---|---|
| `new-page` | Diseña una página nueva para un banco de semillas. | `hallmark` |
| `audit` | Hallmark, audita la lista de semillas sin editar. | `hallmark audit` |
| `redesign` | Hallmark, rediseña la lista y conserva los filtros. | `hallmark redesign` |
| `small-edit` | Corrige una errata en un botón existente. | `none` |

Comprueba la selección real por separado. Mantén desactivados los hooks,
Together, Inspo y las descargas. La generación de imágenes puede enviar
peticiones externas, las herramientas de temas pueden descargar imágenes y
el navegador puede cargar contenido remoto. Revisa por separado los derechos
de imágenes y fuentes antes de reutilizarlas.

El validador opcional `scripts/sloplint.mjs` puede escribir informes. Considera
solo una ejecución revisada y aislada con datos sintéticos y almacenamiento
temporal, sin red, credenciales, renderizado ni URL. No es automático.
Registra `not_run` si se omitió, `unknown` si falta evidencia y `pass` solo
tras comprobar el éxito.

### 2. `codegraph install` no entendería la config ni aguantaría el symlink

Dos motivos, y el segundo es el que duele:

1. Escribe en `~/.config/opencode/opencode.jsonc`. Como esa ruta es un symlink
   a este repo, podría sustituir el enlace por un fichero normal y dejar la
   config fuera de git sin avisar.
2. **Su propio snippet sigue en formato v1.** `make codegraph-snippet` lo
   enseña: cuelga de `mcp` en vez de `mcp.servers`, y usa `enabled: true` en vez
   de `disabled`.

Por eso el bloque de codegraph en `mcp.servers` está **copiado a mano** en forma
v2, y el target instala solo el CLI.

### 3. Las listas de opencode no leen el disco, y `reload` no siempre basta

`opencode mcp list`, `opencode plugin list` y `opencode debug agents` no leen los
ficheros: preguntan al **service en background**. Ese service guarda un snapshot
de la config, así que hay dos fallos distintos que se confunden:

- **Service desfasado** — está vivo pero con la config de antes. Responde «No MCP
  servers configured» y un catálogo de agents con solo los de fábrica. Lo arregla
  `opencode reload`.
- **Service muerto** — no está. La CLI devuelve el catálogo **vacío**, y `reload`
  no lo resucita. Hay que matarlo (`pkill -f 'opencode serve --service'`) para
  que la CLI lo levante ya con la config buena.

Y un tercero: el service se levanta **por demanda** y tarda un par de segundos en
cargar la config global. Si le preguntas nada más arrancar, devuelve el catálogo
vacío y diagnosticas como «desfasado» algo que solo tiene prisa. Por eso
`check.sh` espera antes de sondear, y distingue los dos casos.

No es teoría: sin service, `make check` daba por buenos `plugin list` sin
plugins, `mcp list` sin servidores y `debug agents` con solo los de fábrica,
cuando el disco tenía los 15 skills, los 2 MCP y los 3 agents globales. Los tres
eran falsos negativos del mismo sitio.

### 4. `opencode serve` está autenticado y no tiene `/health`

Al revés que `openchamber serve`. Este imprime una contraseña y su `/api/*` es
`401` sin ella; aquel responde `200` en `/health` sin pedir nada. La consecuencia
práctica: **el mismo `curl /health` que sirve para OpenChamber no prueba nada
aquí**, porque `/health` devuelve el HTML de la SPA. La comprobación real de que
el servidor de opencode está bien es que su log imprima la contraseña, que es lo
que hace `scripts/opencode-serve.sh`.

Para conectar un navegador o una app sin contraseña está `opencode pair`, que
imprime enlaces de un solo uso válidos cinco minutos. Ese enlace va contra el
**service de fondo**, no contra un proyecto concreto, así que no encaja con
`PROJECT=`.

### 5. El `directory` de una sesión puede venir corrupto

`opencode session list --format json` da el `directory` donde se creó cada
sesión, que es lo que permite atribuirlas a un worktree. Pero no siempre es una
ruta POSIX limpia: hay sesiones creadas desde el opencode de **Windows** contra
una ruta de WSL, guardadas con el prefijo UNC pegado al final.

```
/home/ubuntu/proyecto/\\wsl.localhost\Ubuntu\home\ubuntu\proyectos\proyecto
```

Por eso el janitor compara con `realpath` y con igualdad de ruta, y nunca
buscando si una ruta contiene a la otra como texto: eso casa donde no debe y
borra sesiones de otro sitio.

Aparte: las sesiones de la instalación de Windows son **otro almacén**, con
otros ids. Desde WSL no se ven y no hay forma de borrarlas desde aquí.

### 6. No parsees el JSON de opencode con `grep`

Y esto no es una opinión, es la tercera vez que lo rompe el mismo fichero.

`opencode debug agents` devuelve JSON con acentos, comillas y arrays. `check.sh`
lo llevaba con `sed` y `grep`, y falló tres veces seguidas:

1. `tr -d ' '` para aplanar el JSON **borraba el espacio** de `"git *"`. El
   patrón jamás casaba y el diagnóstico salía como «sin excepción git».
2. Medir la posición del deny y del allow sobre el JSON entero comparaba **el
   deny de un agente con el allow del siguiente** en cuanto había más de uno.
3. `grep -bo` cuenta **bytes** y `cut -c` cuenta **caracteres**. Con acentos, los
   dos offsets no son comparables y el recorte sale mal.

Las tres son el mismo error de fondo. Los permisos se comprueban ahora en
`scripts/check-perms.py`, que usa `json.loads` e indexa la lista. La regla
general: si hay un `json` disponible, no lo parsees con `grep`.

Y un cuarto, del mismo barrio: en bash, **un acento grave sin escapar dentro de
comillas dobles es sustitución de comandos**. Si un mensaje lleva el nombre de
una orden entre acentos graves y no los escapas, bash ejecuta esa orden en
cuanto lee la línea. En este repo todos los mensajes llevan el acento grave
precedido de barra, y basta uno sin escapar para que salga `edit: command not
found` en mitad de un diagnóstico.

### 7. El PATH no interactivo de WSL

Una shell no interactiva no trae `~/.local/bin`. Por eso el `Makefile` fija el
PATH y usa `npm --prefix ~/.local i -g`: el `npm` del PATH viene de otra
instalación y sus globales se irían a `/usr/local`, duplicando binarios.

Y lo mismo rompe el `.bat` de OpenChamber, que arranca el server con
`wsl.exe -e bash -lc` y por tanto sin `~/.bashrc`. Sin `OPENCODE_BINARY` explícito
muere con `Unable to locate the opencode CLI on PATH`. No lo quites.

### 8. En los permisos, gana la última regla que coincide

Este es el fallo silencioso que casi se cuela, y por eso `check-perms.py` lo
comprueba. En `agents/reviewer.md` solo se permiten dos consultas concretas de
`git diff`. Un permiso `git *` también admitiría comandos que cambian el índice
o las ramas. `diff.autoRefreshIndex=false` evita que Git reescriba el índice
si solo cambió la fecha de un fichero. Este ejemplo invierte el orden.

```yaml
- action: shell
  resource: "git --no-pager -c diff.autoRefreshIndex=false diff --no-ext-diff --no-textconv"
  effect: allow
- action: shell
  resource: "*"
  effect: deny      # esta gana, y se come el allow de arriba
```

Gana la **última** regla que coincide, así que la regla amplia va **antes**:

```yaml
- action: shell
  resource: "*"
  effect: deny
- action: shell
  resource: "git --no-pager -c diff.autoRefreshIndex=false diff --no-ext-diff --no-textconv"
  effect: allow     # esta gana, y es la excepción que queríamos
```

El síntoma es desconcertante: el reviewer existe, responde con soltura, y no
puede ni ejecutar `git diff`. No da ningún error; simplemente nunca ve el cambio.
Con `read` pasa lo mismo al revés: añadir un `read allow *` al final anularía la
protección que opencode pone sobre los `.env`, y por eso el reviewer no toca los
permisos de lectura.

## Guía de instalación de OpenCode

### OpenCode y OpenChamber

OpenCode lee los ajustes de `~/.config/opencode/`. La instalación local enlaza esa configuración con los archivos versionados de este repositorio.

Usa WSL, Linux o macOS con las herramientas de GNU. Necesitas OpenCode **v2** en el `PATH`, Bash, Make, Git, Python 3, Node.js y npm. Revisa [la configuración](opencode.jsonc) antes de enlazar el perfil global.

> **Claude Code.** Esta configuración fija `@openchamber/opencode-claude@1.4.1`. El [aviso de npm](https://www.npmjs.com/package/@openchamber/opencode-claude) indica que el complemento está obsoleto y que OpenCode ofrece soporte nativo desde la versión 2.2.3. Revisa tu versión y tu configuración antes de usarlo.

```sh
git clone https://github.com/sergioSN/ai-dev-harness.git
cd ai-dev-harness
mkdir -p "$HOME/projects"  # directorio del enlace de compatibilidad
make setup    # enlaza la config, instala la CLI de codegraph, y comprueba
make check    # el estado real, preguntando al propio opencode
```

Para usar OpenChamber instala la interfaz web con `npm --prefix ~/.local i -g @openchamber/web`. El lanzador de escritorio requiere además WSL y OpenChamber Desktop instalado **en Windows**. Las reglas y los agentes de OpenCode funcionan sin OpenChamber.

> **Dónde lo clones importa.** Los Makefiles de tus proyectos apuntan a este repo
> por ruta, así que si no está donde esperan, fallan al buscar los lanzadores. Si vienes del repo anterior, `make setup` deja un symlink en la
> ruta antigua y tus Makefiles siguen funcionando sin tocarlos.

## Uso de los lanzadores de OpenCode y OpenChamber

```sh
make opencode            PROJECT=...   # el TUI
make opencode-web        PROJECT=...   # la web de opencode, en el 4096
make openchamber-web     PROJECT=...   # la UI de OpenChamber, en el 3001
make stop                               # para los dos servidores
make status                             # qué hay en marcha
```

**Guarda los cambios en todas las ventanas de OpenChamber Desktop antes de iniciarlo desde WSL.** El lanzador de Windows fuerza el cierre de los procesos de OpenChamber. Comprueba que WSL encuentre `cmd.exe` y pasa a Make el `PATH` de la sesión para que pueda ejecutarlo.

```sh
command -v cmd.exe && make openchamber-desktop PROJECT="$PROYECTO" PATH="$PATH"
```

Los cuatro lanzadores y los alias `desktop` y `web` necesitan `PROJECT=` para
identificar el proyecto. Puedes consultar los servicios con `make status` y
detenerlos con `make stop` desde el directorio del arnés.

Los lanzadores web y de escritorio comprueban las actualizaciones al arrancar. Usa `SKIP_UPGRADE=1` para omitir la comprobación.

**`opencode-web` te imprime una contraseña.** `opencode serve` arranca
autenticado y su API responde `401` sin ella, así que el target la captura del
log y te la enseña. Sin eso tendrías una web en blanco sin explicación.

### Sincronizar copias de sesiones WSL/Windows

Desde Ubuntu/WSL, con OpenCode V2 instalado en ambos entornos y sus servicios
locales disponibles, ejecuta:

```sh
make sync-sessions                    # previsualiza ambas direcciones
make sync-sessions APPLY=1            # sincroniza ambas direcciones
make sync-sessions APPLY=1 DIRECTION=wsl-to-windows
make sync-sessions APPLY=1 DIRECTION=windows-to-wsl
```

La herramienta usa la API HTTP completa de ambos servicios: consulta el de Windows
mediante un puente local PowerShell porque `localhost` de Windows no es accesible
directamente desde WSL. Así no usa el export truncado de la CLI ni manipula SQLite.
Importa en orden padre/hija. **Nunca reutiliza el ID original ni sobrescribe una
sesión**: cada contenido nuevo crea una sesión copia con ID determinista propio.
Las repeticiones son idempotentes. Al detectar que cambiaron tanto el origen como
su última copia, registra la divergencia y no propaga esa versión automáticamente.
Las copias no se re-sincronizan hacia el origen como sesiones nuevas.

Solo procesa directorios existentes cuya ubicación física puede verificarse:
traduce Linux/UNC WSL y rutas de unidades montadas con `wslpath`; omite las rutas
que no se pueden traducir o validar. No configura equivalencias arbitrarias de
raíces. No sincroniza borrados de sesiones.

La procedencia queda en `~/.local/state/opencode/session-sync.json`: IDs y hashes
SHA-256 de los exports de origen y destino, nunca los mensajes. El manifiesto y el
bloqueo tienen permisos privados; no ejecutes dos sincronizaciones concurrentes.
La vista previa no importa ni escribe procedencia. Los errores no muestran el
cuerpo de conversaciones ni credenciales.

Los exports se obtienen por API sin truncamiento. Para enviar a Windows se usa un
JSON temporal privado en WSL (necesario para no superar el límite de argumentos
de Windows), que se elimina al cerrar la petición; una terminación abrupta puede
dejarlo en el directorio temporal. El manifiesto no guarda contenido de sesiones.
El servicio WSL se lee desde
`~/.local/state/opencode/service.json`; el puente consulta el archivo equivalente
del perfil Windows. No envía sesiones a RuleSync ni a ningún servicio externo.
Requiere Python 3, interop WSL, PowerShell de Windows, `wslpath` y ambos servicios
de OpenCode disponibles.

## Si algo falla

### Codex local y Codex Cloud

Si falta una skill o un agente, comprueba los archivos instalados con
`--verify` según la guía de tu entorno. En Codex local, abre una sesión
nueva tras instalar los perfiles. En Cloud, comprueba qué agentes expone la
tarea y sigue el [inicio explícito de cada tarea](docs/codex.es.md#inicio-explícito-de-cada-tarea-en-codex-cloud)
si el catálogo omite una skill.

### OpenCode y OpenChamber

| Síntoma | Causa |
|---|---|
| La web de opencode carga y no muestra nada | Falta la contraseña; mira lo que imprimió el target. |
| `openchamber: not found` | Target de Make ejecutado sin `PATH` explícito. |
| `Unable to locate the opencode CLI` | Falta `OPENCODE_BINARY` en el `.bat` de la Desktop. |
| La Desktop de OpenChamber abre sin sesiones | No está conectada al server de WSL: se abrió con su propio server de Windows. |
| `[ipc] rejected ... from non-local origin` | Se cargó la UI remota en vez de la empaquetada. |
| Las dos mitades van de versiones distintas | Revisa [cómo se actualizan](NOTAS.md#actualizaciones-automáticas) y comprueba ambas instalaciones antes de permitir un cambio de versión mayor. |

```sh
make check   # pregunta a opencode qué ve, y dice qué está mal
```

Logs:

```sh
wsl -d Ubuntu -e tail -n 30 /tmp/openchamber-serve.log
wsl -d Ubuntu -e tail -n 30 /tmp/opencode-serve/4096.log
```
