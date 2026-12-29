# Diagnóstico local de un snapshot Git revisado

## Problema y alcance
La política evalúa declaraciones. Acotar una primera ejecución a dos lecturas
locales sobre bytes aislados. No ejecutar Git, comandos configurables, modelos,
red, publicación ni escrituras en el checkout.

## Diseño
Un directorio privado fuera del proyecto contiene dos objetos Git sin comprimir
y los ámbitos de política. El host aporta el SHA revisado. La simulación
calcula el ID del contenido y los permisos. Al confirmar ese ID, el lector
inspecciona padres del commit y tipos del árbol raíz con límites fijos.
Un bloqueo exclusivo protege un único registro por directorio. Una reserva
duradera precede a cada acción. Reanudar solo desde una pausa confirmada.
Cero reintentos y dos acciones por ejecución. Duración acumulada acotada.

## Casos límite y aceptación automática
- A1. Simulación sin cambios, SHA y árbol vinculados, ID estable y aprobación exacta.
- A2. Validar ambos permisos y rechazar rutas inseguras, objetos alterados y extras.
- A3. Verificar exclusión, pausa, reanudación, repetición, límites y estado incierto.
- A4. Ejecutar con objetos de un repositorio sintético sin modificarlo ni divulgar nombres.

## Decisiones descartadas
El proceso no recibe rutas de proyecto ni invoca Git. Así no interpreta
configuración, enlaces ni hooks de una copia no confiable.

## Decisiones pendientes y aceptación humana
H1. El mantenedor verificará el contrato del directorio privado y los límites
de confianza. Sin integración en clientes ni ejecutor general en esta fase.
