# Evaluación previa de una acción de rutina

## Problema y alcance
Un permiso de trabajo local no permite publicar. Un límite por intento tampoco
acota el gasto acumulado. Evaluar una sola solicitud declarada sin efectos
externos, dependencias nuevas ni cambios en perfiles o instrucciones globales.

## Diseño
El host compone un documento v1 con dos límites independientes (rutina y
proyecto), consumo previo y una acción. Ambos deben admitir el proyecto, modo,
operación y destino. Los vetos prevalecen. Toda acción requiere un coste máximo
en céntimos y límites finitos. El host conserva y reserva el consumo.
La CLI solo devuelve la decisión sobre los datos aportados.

## Casos límite y aceptación automática
- A1. Verificar las cuatro capacidades y el cruce de permisos en ambos sentidos.
- A2. Denegar destinos excluidos, otros proyectos, efectos sin soporte y datos ambiguos.
- A3. Detener ante coste desconocido, exceso acumulado, reintentos agotados o pausa.
- A4. Probar el ejemplo por stdin, salidas estables y ausencia de escrituras.

## Decisiones descartadas
No interpretar comandos ni inferir operaciones a partir de texto. No integrar
la política en doctor, que comprueba instalaciones y catálogos.

## Decisiones pendientes y aceptación humana
H1. El mantenedor revisará el contrato y las obligaciones del host antes de
adoptarlo. No se autoriza aquí un ejecutor ni la persistencia de estado.
