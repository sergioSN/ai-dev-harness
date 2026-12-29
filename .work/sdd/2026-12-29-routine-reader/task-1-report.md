# Verificación

- A1–A4. Ocho pruebas de CLI con Git sintético, sin ejecutables en PATH del
  lector. Incluyen denegaciones, bloqueo concurrente, manipulación del estado,
  reserva incierta, pausa, reanudación y comparación del proyecto antes y después.
- Base integrada e429e65. Pasaron 81 pruebas de unittest discover en tests,
  diez scripts tests/test-*.sh y nueve pruebas de unittest discover en evals.
- Comprobación manual de la guía sobre copias de los objetos de e429e65.
- Sin nuevas dependencias ni consultas de avisos externos. La prueba de
  duración cubre el contador y los límites de reanudación. No simula un
  bloqueo del sistema de archivos. El límite de un segundo mide el diagnóstico.
