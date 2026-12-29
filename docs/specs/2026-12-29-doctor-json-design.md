# doctor-json

## Problema
Las rutinas tendrían que interpretar mensajes humanos.

## Alcance y diseño
Añadir doctor --json con schema_version 1 y resultados separados para perfil, catálogo, activación y lectura manual. Conservar el modo humano y sus códigos. Sin sondas de comportamiento.

## Casos límite
Sin catálogo o prueba de ejecución, informar unknown. Pin inválido, perfil incompleto, herramienta ausente o catálogo parcial producen fallo sin filtrar rutas.

## Decisiones pendientes
El mantenedor autoriza la publicación tras revisar el piloto. Sin cambios externos en esta fase.

## Decisiones descartadas
Inferir ejecución del catálogo produciría falsos positivos.

## Aceptación
- A1. Verificar el recorrido normal desde la CLI con perfiles temporales.
- A2. Cubrir los casos límite anteriores y comprobar la salida de error.
- H1. El mantenedor revisará la claridad del JSON en una rutina offline.
