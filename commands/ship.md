---
description: Implementa y verifica un cambio con developer según el riesgo y las reglas del proyecto
agent: developer
---

Estado actual del repositorio:

!`git status --short && git log --oneline -10 && git branch --show-current`

Quiero este cambio:

$ARGUMENTS

Sigue el bucle del agente developer y elige el nivel según las reglas
compartidas y del proyecto. Usa el flujo directo para correcciones claras de
bajo riesgo y revisa un plan ligero antes de editar por defecto. Para SDD
completo por riesgo, coordinación o petición expresa, carga `ship-change`
y sigue la spec, plan, tareas y ledger.

Antes de escribir nada, dime en una frase qué comandos de test, build y lint vas a
usar y de dónde los has sacado. Si el cambio que describo no cabe en el alcance
que he dicho, dímelo y lo acotamos antes de gastar una sesión.
