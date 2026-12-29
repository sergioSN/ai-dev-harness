# identity-transition

## Problema
El lector solo acepta el nombre anterior y update genera enlaces con ese nombre.

## Alcance y diseño
Aceptar las dos fuentes HTTPS exactas en el lock de dos campos. Conservar cada origen al cambiar el SHA y la guía histórica. Preparar README.md y README.es.md sin cambiar remotos.

## Casos límite
Rechazar fuentes manipuladas, revisiones divergentes y enlaces de guía alterados. El parche debe poder revertirse byte a byte.

## Decisiones pendientes
El mantenedor autoriza la publicación tras revisar el piloto. Sin cambios externos en esta fase.

## Decisiones descartadas
Seguir redirecciones haría depender la identidad de la red.

## Aceptación
- A1. Verificar el recorrido normal desde la CLI con perfiles temporales.
- A2. Cubrir los casos límite anteriores y comprobar la salida de error.
- H1. El mantenedor revisará el texto bilingüe y la secuencia de migración.
