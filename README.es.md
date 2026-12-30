# ai-dev-harness

[English](README.md) · [Codex](docs/codex.es.md) · [OpenCode](NOTAS.md#guía-de-instalación-de-opencode)

Un flujo de trabajo reutilizable para que los agentes de IA implementen, prueben y revisen cambios en Codex y OpenCode.

Si alternas entre repositorios o trabajas con varios agentes, puedes compartir el proceso de revisión y mantener los comandos y las restricciones de cada proyecto en su propio `AGENTS.md`.

<a name="qué-contiene"></a>
<a name="agentes-de-opencode-y-codex"></a>
<a name="calidad-del-código-y-dependencias"></a>

## Cómo se trabaja con el arnés

- **Corregir un fallo.** Pide a `developer` que reproduzca el error con una prueba, lo corrija y vuelva a ejecutar las comprobaciones del proyecto.
- **Revisar el cambio.** Pide a `reviewer` que busque regresiones, pruebas ausentes y lógica duplicada. Trabaja en modo de solo lectura.
- **Elegir según el riesgo.** Corrige errores sencillos directamente. Para cambios habituales, revisa un plan breve antes de editar. Usa [ship-change](skills/ship-change/SKILL.md) para cambios críticos o coordinados. En OpenCode, `/ship` se adapta al riesgo. Pide SDD completo en `/ship` o invoca `ship-change` para usarlo incluso en una errata.
- **Comprobar un proyecto.** [Verifica el perfil fijado](docs/codex.es.md#diagnóstico-por-proyecto) y previsualiza la actualización. La presencia de archivos por sí sola no demuestra que se haya activado una skill.

<a name="codex-local-y-codex-cloud"></a>
<a name="opencode-y-openchamber"></a>

## Instalar

Con Git, Python 3 y Bash, prueba el adaptador de Codex en un directorio temporal vacío. Revisa el código antes de ejecutar los scripts.

```sh
git clone https://github.com/sergioSN/ai-dev-harness.git
cd ai-dev-harness
profile=$(mktemp -d) || exit 1
rev=$(git rev-parse HEAD)
python3 -B scripts/install-codex.py --revision "$rev" --home "$profile" --apply
python3 -B scripts/harness.py doctor --revision "$rev" --home "$profile"
```

La prueba verifica un perfil temporal con seis skills y tres roles de agente. El perfil activo queda intacto. Para el uso habitual, elige una instalación.

- [Codex local](docs/codex.es.md#instalación-en-codex-local) o [Codex Cloud](docs/codex.es.md#contrato-de-un-proyecto). Fija una revisión comprobada y verifícala en una sesión nueva.
- [OpenCode v2 y OpenChamber opcional](NOTAS.md#guía-de-instalación-de-opencode). Revisa primero los requisitos y la [configuración](opencode.jsonc). `make setup` cambia enlaces globales e instala herramientas.

<a name="comprobar-y-actualizar-el-arnés-de-un-proyecto"></a>
<a name="uso-de-los-lanzadores-de-opencode-y-openchamber"></a>
<a name="sincronizar-copias-de-sesiones-wslwindows"></a>
<a name="si-algo-falla"></a>
<a name="skills-opcionales-para-otros-proyectos"></a>

## Guías

[Actualizaciones](docs/codex.es.md#actualización-asistida) · [Lanzadores](NOTAS.md#uso-de-los-lanzadores-de-opencode-y-openchamber) · [Copias de sesiones](NOTAS.md#sincronizar-copias-de-sesiones-wslwindows) · [Diagnóstico](NOTAS.md#si-algo-falla) · [Límites de las rutinas](docs/routine-policy.es.md)

**Skills opcionales.** No hace falta instalar skills externas. Puedes consultar [improve-codebase-architecture](https://github.com/mattpocock/skills) para arquitectura, [Impeccable](https://github.com/pbakaus/impeccable) para dar coherencia a la interfaz y [Hallmark](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark) para páginas nuevas. [Ejemplos de diseño](NOTAS.md#hallmark)

<a name="notas"></a>
<a name="licencia"></a>
<a name="codex-local-y-codex-cloud-1"></a>
<a name="opencode-y-openchamber-1"></a>

[Licencia MIT](LICENSE) · [Avisos de terceros](THIRD_PARTY_NOTICES.md)
