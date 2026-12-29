# identity-transition

[Diseño](../specs/2026-12-29-identity-transition-design.md)

1. Tarea única sin dependencias externas. Reproducir A1 y A2 en tests/test_harness.py,
   implementar en scripts/harness_profile.py y scripts/harness.py, actualizar README.md y README.es.md y sincronizar docs/codex.md y docs/codex.es.md.
   Ejecutar python3 -B tests/test_harness.py y bash tests/test-codex-adapter.sh.
   Revisar el diff completo y H1 antes de publicar.

## Piloto y cambio posterior bajo autorización del mantenedor

1. Registrar en privado los 17 consumidores, sus responsables, SHA, guías,
   perfiles, rutinas y origen de snapshots Cloud. Guardar About, topics,
   remotos, alias y rutas previos. No publicar el inventario.
2. Distribuir primero el lector compatible. Mantener el origen antiguo en el
   lock y la guía de cada pin anterior. Ensayar en una copia limpia de un
   consumidor con la [guía de actualización](../codex.es.md), update --prepare,
   git apply --check y doctor sobre el perfil temporal. El instalador exige
   HEAD igual al pin. Actualizar el pin a una revisión compatible antes de
   cambiar la fuente. Confirmar que el flujo anterior sigue operativo.
3. Tras aprobar el ensayo, renombrar en GitHub a **ai-dev-harness**. Verificar
   propietario y SHA por ambas rutas sin depender de la redirección. Ajustar
   enlaces propios y clonación en ambos README. About propuesto en inglés

   > AI development workflows for OpenCode, OpenChamber, local Codex, Codex Cloud and recurring tasks. Pinned profiles, shared skills and offline checks.

   Topics propuestos para revisión junto a los actuales

   `ai-development`, `opencode`, `openchamber`, `codex`, `codex-cloud`,
   `developer-tools`, `spec-driven-development`, `automation`.
4. Probar primero un consumidor con la nueva URL, mismo SHA y perfil limpio.
   Verificar install-codex.py --verify y doctor tanto en local como con un
   snapshot Cloud renovado con objetos Git y procedencia registrada. Revisar
   permisos del conector y ensayar rutinas sin publicar. Si pasa, migrar los
   otros 16 por lotes autorizados. No editar referencias de terceros.
5. Conservar inicialmente el directorio WSL. Cambiar los remotos propios por
   separado. Si se mueve el checkout, mantener un alias de ruta anterior y
   probar los cinco enlaces, lanzadores y worktrees antes de retirar el alias.

Ante una discrepancia, detener el lote. Revertir primero el cambio de origen,
después el parche de revisión con git apply --reverse --check y git apply
--reverse en la copia limpia. Recuperar el perfil previo y verificar doctor.
Restaurar snapshots, alias y remotos registrados. Si hace falta deshacer el
renombre público, confirmar disponibilidad del nombre y autorización antes
de restaurar nombre y metadatos. Mantener ambas fuentes admitidas.
