# Verificación local

- A1 y A2. La CLI comprueba cada combinación de modo y operación en ambos
  ámbitos, destinos exactos, exclusiones, proyectos y efectos sin soporte.
- A3. Casos de igualdad y exceso, coste desconocido y parada en ambos ámbitos.
- A4. Ejemplo ejecutado con python3 -I -B scripts/routine_policy.py por stdin.
  Las pruebas comprueban JSON y código de salida en una carpeta temporal vacía.
- Pasaron 65 pruebas con python3 -B -m unittest discover -s tests y los diez
  scripts tests/test-*.sh. Sin dependencias nuevas ni consulta de avisos externos.
- Autorrevisión de solo lectura. No se probaron acciones reales ni persistencia.
