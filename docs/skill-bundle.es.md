# Una skill opcional para un proyecto

[English](skill-bundle.md) · [Instalación básica](codex.es.md)

Conserva las seis skills básicas y su revisión. Revisa la fuente completa,
licencia, referencias y activación automática antes de optar por una skill.
Markdown puede dar instrucciones al agente. El hash solo permite comparar
los bytes con una revisión de confianza independiente.

`mode=original` es una etiqueta del manifiesto. No acredita procedencia,
integridad de la distribución ni licencia y no concede permisos. El revisor
confirma la fuente y el hash por separado. Usa cabeceras LF con solo `name` y
`description`, en ese orden, y texto sencillo como en el ejemplo.

Antes de aplicar, comprueba el nombre en los catálogos global y nativo del
cliente. Si no puedes comprobarlos o hay otra copia, detente.
`--catalog-checked` declara esa revisión manual. El script no inspecciona el
perfil personal ni demuestra descubrimiento. Revisa ambas rutas del proyecto
y rechaza enlaces, cabeceras no compatibles o nombres fuera de su ubicación
canónica, incluso una copia idéntica en el otro destino.

## Preparación fuera del proyecto

Usa el [manifiesto de ejemplo](writing-for-agents.json) de la
[guía de escritura](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/writing-for-agents)
con licencia MIT. Desde una copia verificada sin conexión, coloca el directorio
completo en `$BUNDLE/payload`, añade allí LICENSE del repositorio y copia el
manifiesto sin cambios como `$BUNDLE/manifest.json`. Conserva el hash aprobado
por separado. Sin archivos adicionales. Usa rutas físicas absolutas.

La versión 1 exige los campos exactos del ejemplo, un nombre, origen HTTPS
de GitHub, commit completo en minúsculas, licencia (MIT, Apache-2.0 o
BSD-3-Clause) y SHA-256 de cada archivo. Reserva original para contenido
íntegro del autor. Toda alternativa necesita nombre distinto, fuente propia
y etiqueta alternative. Máximo 16 archivos de contenido UTF-8 de hasta
256 KiB cada uno. Incluye LICENSE, SKILL.md con cabecera LF (name seguido
de description de una línea), referencias Markdown opcionales en mayúsculas
y opcionalmente agents/openai.yaml solo de presentación como en el ejemplo.
Sin permisos de ejecución, enlaces ni scripts.

## Preparación local o Cloud

Define TOOL como la ruta de scripts/skill_bundle.py en una copia revisada
del arnés con sus módulos, BUNDLE como el paquete aprobado y PROJECT como
la raíz exclusiva del proyecto. Mantén la instalación y controles básicos.
Primero previsualiza. Solo tras aprobar, añade la aplicación y verificación
al Install script.

```sh
set -eu
digest=938942b15bab94541cdfb7a508e255a28a5b6de77057111d46b7396bcfd4875a
make bundle PROJECT="$PROJECT" BUNDLE="$BUNDLE" SKILL=writing-for-agents DIGEST="$digest" RUNTIME="$RUNTIME"
make bundle PROJECT="$PROJECT" BUNDLE="$BUNDLE" SKILL=writing-for-agents DIGEST="$digest" RUNTIME="$RUNTIME" APPLY=1 CATALOG_CHECKED=1
make bundle-verify PROJECT="$PROJECT" BUNDLE="$BUNDLE" SKILL=writing-for-agents DIGEST="$digest" RUNTIME="$RUNTIME"
```

Desde el checkout revisado del arnés, usa los comandos anteriores o, sin Make, esta alternativa con el mismo hash.

```sh
check_skill() {
  python3 -B "$TOOL" "$BUNDLE" writing-for-agents "$digest" --project "$PROJECT" --runtime "$RUNTIME" "$@"
}
check_skill
check_skill --apply --catalog-checked
check_skill --verify
```

Define RUNTIME antes del ejemplo. Usa `codex` para `.agents/skills/` u
`opencode` para `.opencode/skills/`, incluido OpenChamber.
Omite proyecto y opciones para validar solo el paquete. La instalación prepara
un directorio temporal y lo renombra en el destino elegido. Una copia idéntica
queda intacta. Conflictos y verificaciones fallidas devuelven 2. Usa un único
escritor de confianza. Tras una interrupción inspecciona el destino antes de
reintentar. Para revertir, verifica los bytes y mueve fuera del catálogo solo
el directorio recién instalado. Conserva cualquier copia previa.

Cuando proceda, el propietario de Cloud debe elegir **Save and publish** y
verificar una instantánea nueva. Comprueba el nombre en el catálogo real del
cliente elegido. OpenChamber usa el runtime OpenCode conectado. Si falta,
deja pendiente el descubrimiento y comprueba sus rutas de proyecto sin
duplicar la skill. Solo acredita activación con selección observada. Si cada
cliente necesita una selección distinta, usa espacios separados porque
pueden compartir las rutas del proyecto.

Prioriza las adaptaciones existentes de Pocock. Aplaza retro hasta revisar el
acceso a sesiones. [Hallmark e Impeccable](../NOTAS.md#hallmark) se consideran
aparte para páginas nuevas y refinamiento de interfaz respectivamente. No
etiquetes como originales versiones que omitan scripts.
