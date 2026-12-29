# Inspeccionar una copia Git revisada sin conexión

[English](routine-reader.md) · [Política](routine-policy.es.md)

El lector para Linux y WSL cuenta padres del commit y entradas de la raíz,
incluidos enlaces simbólicos y submódulos. Nunca sigue entradas, abre el
proyecto, invoca Git ni ejecuta órdenes de entrada. Solo admite objetos Git SHA-1.

## Preparar la copia privada

Usa un anfitrión local de confianza y una revisión comprobada del arnés.
Verifica por separado el repositorio, el ID de proyecto y el SHA completo.
Desde la raíz del arnés, define `PROJECT` con la ruta del clon local de
confianza y `REV` con el SHA revisado. La preparación se ejecuta fuera del
lector. Usa un sistema de archivos local privado con flock, renombrado
atómico y fsync. Cada archivo admite hasta 65 536 bytes.

```sh
BOX=$(mktemp -d /tmp/routine.XXXXXXXX)
cp docs/routine-reader.json "$BOX/policy.json"
GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 git --no-replace-objects -C "$PROJECT" cat-file commit "$REV" > "$BOX/commit.raw"
GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 git --no-replace-objects -C "$PROJECT" cat-file tree "$REV^{tree}" > "$BOX/tree.raw"
python3 -I -B -S scripts/routine_reader.py "$BOX" demo "$REV"
```

El ejemplo permite a `demo` dos lecturas gratuitas. Revisa ambos ámbitos.
El anfitrión debe aportar la política vigente y vincular el proyecto al SHA.
El lector comprueba ambos permisos, calcula el hash del commit y contrasta
el árbol con su primera cabecera. La simulación lee las entradas sin crear
estado. El ID vincula la versión del contrato y los bytes exactos de la
política y ambos objetos.

## Confirmar y reanudar

Tras la revisión, guarda en `ID` el identificador de la simulación. Para
pausar después de la primera acción ejecuta

```sh
python3 -I -B -S scripts/routine_reader.py "$BOX" demo "$REV" --apply "$ID" --step
```

Conserva el valor devuelto en `receipt` por separado como `RECEIPT`. Vuelve a
comprobar la autorización. Reanuda solo desde una pausa confirmada, con las
mismas entradas y el comprobante de confianza.

```sh
python3 -I -B -S scripts/routine_reader.py "$BOX" demo "$REV" --resume "$RECEIPT"
```

Omite `--step` para ambas acciones en una llamada. Cada directorio admite una
ejecución, dos acciones, cero reintentos y un segundo acumulado de diagnóstico
(`elapsed_ns`, sin preparación, validación, escritura de estado ni pausas).
El bloqueo exclusivo del directorio serializa lectores cooperativos. El lector
reserva cada acción en `state.json` antes de inspeccionar los bytes en memoria.
Solo escribe ese resumen y su reemplazo temporal. Una ejecución completa no
puede reanudarse. Detente si el código es distinto de cero, falta la salida,
hay una reserva pendiente o queda un temporal. Revisa el estado antes de repetir.

## Límites de confianza

Usa un directorio exclusivo del propietario (0700) fuera de los proyectos.
Protégelo junto con sus directorios superiores de ediciones concurrentes.
No tomes el comprobante de un estado sin verificar. Los hashes detectan
cambios respecto a una referencia de confianza. No autentican revisores,
impiden restauraciones por el mismo usuario ni coordinan copias. El anfitrión
debe aplicar esas restricciones, detenerse si se revoca la autorización y
proteger o eliminar la copia tras revisarla. Los objetos contienen nombres
y texto del commit. Comparte únicamente el resumen.
