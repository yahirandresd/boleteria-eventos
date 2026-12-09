# Guion de validación manual · CU-07 Emitir y entregar boletas

Estado: **validación completa en `main`**. La [validación de cierre](#validación-de-cierre-en-main) reúne los escenarios 1–14, el cotejo final de QR y la evidencia de recuperación y concurrencia. Se conservan las ejecuciones previas de [Yahir](#evidencia-de-yahir) y [Carlos](#evidencia-de-carlos). Este guion cubre [T-35 #470](https://github.com/yahirandresd/boleteria-eventos/issues/470), la [especificación](spec.md) y la validación prevista en el [plan](plan.md).

Carlos ejecuta los escenarios 1–5, 7–9 y 12–14. Yahir ejecuta 6, 10 y 11, y coteja los QR con sus códigos. Coordinar con Jesús la recuperación tras reinicio y comparar la evidencia con el [PR #345 de CU-06](https://github.com/yahirandresd/boleteria-eventos/pull/345).

## Preparación

1. Usar una copia de demostración de PostgreSQL 18 con el esquema de la revisión a validar. Apuntar `DATABASE_URL` exclusivamente a esa copia. Anotar el commit, el adaptador de mensajería y las opciones del reloj y la pasarela.
2. Confirmar que la composición de CU-06 invoca los puertos de emisión y avisos, y que CU-07 tiene configurados el QR, la mensajería y el ciclo de recuperación (T-33 y T-34). Para los pasos de compra incumplible, consulta o cancelación, usar también la versión integrada de CU-06, CU-11 o CU-09 que corresponda.
3. Usar el reloj controlable y la pasarela diferida de demostración. Preparar una variante por ejecución para que un ciclo periódico no procese avisos o solicitudes de otros escenarios. Inicializa el reloj de la copia con la fecha del escenario antes de arrancar, como se indica a continuación.
4. Para comprobar cantidades enviadas, usar un registro de consola o un `mensajes.jsonl` independiente por ejecución. Guardar los conteos antes y después de cada acción. Para revisar el estado de un único intento de envío, medir antes de que entre el siguiente ciclo.
5. Los cambios de configuración y los dobles de los escenarios 5, 11 y 13 viven en la copia de validación. Si se usa una pausa para observar un instante exacto, se configura en el entorno local y se anota en la evidencia.

### Inicializar el reloj al arrancar o reiniciar

`RelojControlable` mantiene la hora en memoria. Si se crea sin fecha de inicio, toma la hora del sistema. El formulario `/demostracion/reloj` solo puede adelantarlo. Para arrancar en una fecha de prueba, selecciona por configuración una variante temporal de ese mismo reloj. Desde la raíz del repositorio y con el entorno del proyecto activo, ejecuta en PowerShell:

```powershell
$relojPrueba = Join-Path $env:TEMP ('boleteria-cu07-reloj-' + [Guid]::NewGuid())
New-Item -ItemType Directory -Path $relojPrueba | Out-Null
@'
from datetime import datetime
from os import environ

from adaptadores.salida.reloj.reloj_controlable import RelojControlable


class RelojValidacionCu07(RelojControlable):
    def __init__(self) -> None:
        inicio = datetime.fromisoformat(environ["CU07_RELOJ_INICIO"])
        super().__init__(inicio=inicio)
'@ | Set-Content -LiteralPath (Join-Path $relojPrueba 'reloj_validacion_cu07.py') -Encoding utf8

$relojAnterior = $env:RELOJ
$rutaAnterior = $env:PYTHONPATH
$inicioAnterior = $env:CU07_RELOJ_INICIO
try {
    $env:RELOJ = 'reloj_validacion_cu07.RelojValidacionCu07'
    $env:PYTHONPATH = (@($relojPrueba, $rutaAnterior) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
    $env:CU07_RELOJ_INICIO = '2026-12-10T10:00:00-05:00'
    python -m uvicorn main:app --app-dir src
} finally {
    $env:RELOJ = $relojAnterior
    $env:PYTHONPATH = $rutaAnterior
    $env:CU07_RELOJ_INICIO = $inicioAnterior
    Remove-Item -LiteralPath (Join-Path $relojPrueba 'reloj_validacion_cu07.py')
}
```

Comprueba la hora en `/demostracion/reloj` antes de confirmar el pago. Para repetir una variante, detén la aplicación, prepara sus datos y elige la hora inicial antes de arrancarla. Para `13r`, conserva la misma base y reinicia con `CU07_RELOJ_INICIO` igual a la hora de interrupción, por ejemplo `2026-12-10T10:05:00-05:00`. Así el ciclo de recuperación arranca en la hora esperada, incluso antes de abrir el formulario del reloj.

## Datos de partida

Todos los casos usan un evento publicado el **20 de diciembre de 2026 a las 19:00**, zona horaria de Colombia. Localidad **General**, **2** boletas solicitadas, **40000** pesos cada una. La reserva se crea el **10 de diciembre a las 10:00**, vence a las **10:10** y el pago pendiente se registra a las **10:03**.

| Variante | Datos que cambian |
|---|---|
| `01a`, `02a`, `04`, `05`, `07`, `08a`, `08b`, `09`, `10a`, `10b`, `11`, `12`, `13`, `13r`, `14` | Reserva general de 80000 y aforo 100. |
| `01b` | Confirmar a las 10:11 con cupo suficiente. |
| `02b` | Documento de demostración de estudiante, descuento aplicado y total de 60000. |
| `03` | Aforo 2. Una reserva de otro comprador ocupa 1 cupo; la reserva de prueba ya venció al confirmar a las 10:11. |
| `06` | Tres reservas de dos boletas en el mismo evento, con documentos diferentes. |

### Carga en la copia de PostgreSQL

Ejecutar en `psql`, con la aplicación detenida. Elegir el valor de `caso` de la tabla y usar una base de demostración limpia para repetir una variante. El bloque carga antecedentes, incluido un pago pendiente ya enrutado. La aprobación, el reembolso, la emisión y la mensajería se disparan desde la aplicación. Se guarda `numero_intento = 1` para cada uno de estos primeros intentos.

```sql
\set ON_ERROR_STOP on
\set caso '01a'
BEGIN;

INSERT INTO eventos (identificador, nombre, lugar, inicio, estado)
VALUES ('cu07-' || :'caso', 'Concierto de fin de año',
        'Auditorio central', '2026-12-20 19:00:00-05', 'publicado');

INSERT INTO localidades (identificador_evento, nombre, aforo, precio)
VALUES ('cu07-' || :'caso', 'General',
        CASE WHEN :'caso' = '03' THEN 2 ELSE 100 END, 40000);

INSERT INTO reservas (
    identificador, identificador_evento, identificador_localidad, documento,
    correo, celular, cantidad, creacion, vencimiento, estado, valor, descuento_aplicado
)
SELECT l.identificador_evento || '-r' || n, l.identificador_evento, l.identificador,
       CASE WHEN :'caso' = '02b' THEN '1053000222' ELSE (1053000110 + n)::text END,
       'cu07-' || :'caso' || '-r' || n || '@example.com', '3000000000',
       2, '2026-12-10 10:00:00-05', '2026-12-10 10:10:00-05',
       'vigente', CASE WHEN :'caso' = '02b' THEN 60000 ELSE 80000 END, :'caso' = '02b'
FROM localidades l
CROSS JOIN generate_series(1, CASE WHEN :'caso' = '06' THEN 3 ELSE 1 END) AS serie(n)
WHERE l.identificador_evento = 'cu07-' || :'caso';

INSERT INTO reservas (
    identificador, identificador_evento, identificador_localidad, documento,
    correo, celular, cantidad, creacion, vencimiento, estado, valor, descuento_aplicado
)
SELECT 'cu07-03-ocupacion', identificador_evento, identificador, '1053000999',
       'ocupacion@example.com', '3000000001', 1,
       '2026-12-10 10:00:00-05', '2026-12-10 10:10:00-05', 'pagada', 40000, false
FROM localidades
WHERE :'caso' = '03' AND identificador_evento = 'cu07-03';

INSERT INTO pagos (identificador, identificador_reserva, referencia, numero_intento, valor, creacion, estado)
SELECT identificador || '-intento-1', identificador, identificador || '-pago',
       1, valor, '2026-12-10 10:03:00-05', 'pendiente'
FROM reservas
WHERE identificador_evento = 'cu07-' || :'caso'
  AND identificador LIKE 'cu07-' || :'caso' || '-r%';

INSERT INTO pasarelas_por_referencia (referencia, pasarela)
SELECT p.referencia, 'adaptadores.salida.pagos.pasarela_diferida.PasarelaDiferida'
FROM pagos p
JOIN reservas r ON r.identificador = p.identificador_reserva
WHERE r.identificador_evento = 'cu07-' || :'caso';

COMMIT;
```

La reserva principal es `cu07-<caso>-r1` y la referencia es `cu07-<caso>-r1-pago`. Para el 6 se usan también `r2` y `r3`. Para el 5 y el 13, obtener un código real de otra reserva ya emitida en un evento separado y conservarlo como `C`. Preparar esa reserva de control antes de activar el doble de colisiones.

Con el reloj a la hora que indica cada escenario, enviar la confirmación desde PowerShell. Ajustar la referencia al caso que se cargó.

```powershell
$referencia = 'cu07-01a-r1-pago'
$confirmacion = @{ referencia = $referencia; resultado = 'aprobado' } | ConvertTo-Json -Compress
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/confirmaciones-pago' -ContentType 'application/json' -Body $confirmacion
```

### Consultas de evidencia

Ejecutarlas antes y después de la acción relevante. Para avisos de compras incumplibles o cancelaciones, conservar el tipo separado de `entrega`. Comparar los mensajes por destinatario y por códigos de la reserva.

```sql
\set reserva 'cu07-01a-r1'
SELECT identificador, estado, cantidad, valor, descuento_aplicado
FROM reservas WHERE identificador = :'reserva';

SELECT referencia, estado, valor, respuesta_pasarela, intentos_reembolso
FROM pagos WHERE identificador_reserva = :'reserva' ORDER BY creacion;

SELECT referencia_pago, estado
FROM solicitudes_emision WHERE identificador_reserva = :'reserva';

SELECT identificador, codigo, valor, estado, length(qr) AS longitud_qr
FROM boletas WHERE identificador_reserva = :'reserva' ORDER BY identificador;

SELECT tipo, estado, intentos, destinatario
FROM notificaciones WHERE identificador_reserva = :'reserva' ORDER BY identificador;
```

Para el QR, guardar el PNG que resulta de decodificar el Base64 puro de cada boleta y leerlo con un lector de QR. Comparar el texto leído con el valor de `boletas.codigo`. En el archivo de mensajes, comprobar que el texto incluye los códigos y que los adjuntos coinciden con las imágenes persistidas.

## Escenarios

| # | Acción | Resultado esperado para registrar |
|---|---|---|
| 1 | Confirmar `01a` a las 10:05 y `01b` a las 10:11, en ejecuciones separadas. | En ambas, pago aprobado, reserva pagada, solicitud completada, 2 boletas con códigos distintos y QR que contienen sus códigos. Un mensaje con el evento y ambas boletas. Una notificación de entrega `enviada` con 1 intento. |
| 2 | Confirmar `02a` y `02b` a las 10:05. | General: 40000 y 40000. Estudiante: 20000 en la primera y 40000 en la segunda. Las sumas coinciden con los totales de la reserva. |
| 3 | Confirmar `03` a las 10:11. | CU-06 solicita el reembolso. Cero boletas y cero notificaciones o mensajes de tipo entrega. Puede existir aviso de compra incumplible. |
| 4 | Enviar la misma referencia a las 10:05, 10:06 y 10:07. Revisar después de cada aprobación. | Se conservan los mismos 2 identificadores de boleta y códigos, una notificación de entrega y un solo mensaje. |
| 5 | Configurar en la copia local la secuencia libre, `C`, libre para los códigos de esta reserva. Confirmar a las 10:05. | El segundo código descarta `C`. Se guardan 2 boletas con códigos diferentes y ninguna comparte el código de la reserva de control. |
| 6 | Confirmar las tres reservas de `06` mientras están vigentes. Revisar el generador configurado y sus 6 códigos. | Sin duplicados ni códigos consecutivos. La implementación obtiene al menos 128 bits aleatorios por código. Conservar los seis códigos y la referencia al código del generador. |
| 7 | Confirmar con `MensajeriaArchivo` y `MENSAJERIA_FALLA=si`. Consultar CU-11 con la reserva y su documento. | Pago aprobado, reserva pagada y 2 boletas visibles. Aviso `pendiente` con 1 intento y ningún mensaje escrito. |
| 8 | Partir del escenario 7. En `08a` cambiar a mensajería funcional para un reintento; en `08b` mantener la falla por un reintento. | `08a`: `enviada`, 2 intentos y un mensaje con las mismas boletas. `08b`: `pendiente`, 2 intentos y ningún mensaje escrito. Los identificadores y códigos no cambian en ninguna variante. |
| 9 | Mantener la falla hasta el cuarto intento, registrar ese estado y ejecutar un quinto. Observar otro ciclo y consultar CU-11. | `atencion_manual` con 5 intentos. El ciclo adicional deja el contador en 5. Se conservan el pago aprobado, la reserva pagada y las 2 boletas consultables. |
| 10 | Confirmar `10a` con mensajería de consola. Cambiar solo `MENSAJERIA` a la clase de archivo, reiniciar y confirmar `10b`. | Una entrega en consola para la primera variante y una línea con códigos y adjuntos en `mensajes.jsonl` para la segunda. Registrar el cambio de configuración y comprobar con `git status --short -- src` que el código permanece igual. |
| 11 | En una copia aislada, agregar un adaptador de demostración que implemente `ServicioMensajeria` y seleccionarlo por configuración. Confirmar otra compra viable. | Una entrega por el adaptador nuevo. En la comparación de Git con el commit de partida, cero archivos modificados en `src/hexagono/`. |
| 12 | Dejar un aviso de entrega pendiente con 1 intento fallido. Cancelar por CU-09 y ejecutar un ciclo de avisos con mensajería funcional. | La reserva queda anulada, la notificación de tipo `entrega` queda en `descartada` con el mismo contador y la mensajería no recibe ninguna entrega para esa reserva. Registrar por separado cualquier aviso de cancelación. |
| 13 | Configurar la secuencia libre, `C`, `C`, `C`. Confirmar a las 10:05 y tomar la evidencia antes del siguiente ciclo. Habilitar códigos libres de nuevo y retomar. | Antes del reintento: pago aprobado, reserva pagada, emisión pendiente, cero boletas, cero notificaciones de entrega y cero mensajes de entrega. Después: solicitud completada, 2 boletas y un solo mensaje con notificación `enviada` y 1 intento. |
| 14 | Repetir la primera mitad del 13. Antes de recuperar, cancelar el evento por CU-09. Ejecutar después el ciclo de emisión. | La solicitud deja de estar pendiente. Cero boletas y cero notificaciones o mensajes de entrega. Registrar por separado cualquier aviso de cancelación. |

## Recuperación y concurrencia

| Comprobación | Pasos | Evidencia esperada |
|---|---|---|
| Reinicio con emisión pendiente (#345) | En `13r`, detener la aplicación justo después de confirmar la transacción de Pago y antes de invocar la emisión. Consultar la base con el proceso parado y volver a arrancar con la misma base y la hora de interrupción configurada en el reloj de validación. Esperar el ciclo o invocar la tarea periódica una vez. | Antes del reinicio: pago aprobado, reserva pagada, solicitud pendiente, cero boletas y cero avisos de entrega. Después: solicitud completada, exactamente 2 boletas y una entrega. |
| Dos recuperaciones simultáneas | En una ejecución fresca del 13 o `13r`, mantener pendiente la misma solicitud. Con códigos libres, lanzar dos llamadas simultáneas a la tarea de emisión contra la misma base. | Dos ejecuciones observadas. En PostgreSQL, una solicitud completada, 2 boletas y una sola notificación de entrega. |
| Dos envíos simultáneos | Preparar una entrega pendiente con 1 intento previo por falla. Con mensajería funcional, lanzar dos llamadas simultáneas a la tarea de avisos con el mismo archivo de salida. Esperar ambas. | Se agrega una sola línea al archivo y el contador aumenta en 1. Se conservan las mismas boletas. |

Si aún falta un punto de entrada manual para lanzar las tareas, usar las instancias que compone la aplicación en una copia local. Ejecutar cada llamada con su propia unidad de trabajo, contra el mismo PostgreSQL. Dos llamadas en serie no sirven como evidencia de concurrencia.

## Registro de ejecución

Por variante, anotar **commit**, responsable, hora del reloj, configuración, resultado observado y enlace a la evidencia. Registrar por separado los estados **pendiente**, **cumple**, **no cumple** o **bloqueado**, con el motivo. Cerrar T-35 cuando se hayan ejecutado los escenarios y revisado la evidencia de ambos responsables.

### Evidencia de Yahir

Ejecución del **9 de diciembre de 2026** sobre `2f67abea6e2f5b97d549bdff02fed29c820e8bba` (`origin/main`), con Python 3.12.5, las versiones de `requirements.txt` y PostgreSQL 18.7 en un contenedor temporal con almacenamiento en memoria. Se cargaron los datos sintéticos del guion en bases de demostración. Las variantes `10a` y `10b` usaron la misma base y se cargaron por separado con la aplicación detenida.

Se usó `PasarelaDiferida` y el reloj controlable del guion, inicializado el 10 de diciembre de 2026 a las 10:00 de Colombia. Se confirmó en `/demostracion/reloj` el avance a las 10:05 antes de los `POST /confirmaciones-pago`. Las seis confirmaciones devolvieron HTTP 204. Después de cada grupo de confirmaciones se observaron las reservas `pagada`, los pagos `aprobado` a las 10:05 y las solicitudes `pendiente`, con cero boletas y cero avisos de entrega. Al entrar el ciclo periódico real de 30 segundos, cada solicitud pasó a `completada` y dejó dos boletas `emitida` de 40000 pesos y un aviso de tipo `entrega` en `enviada` con 1 intento.

| Escenario | Variante | Estado | Resultado observado |
|---|---|---|---|
| 6 | `06` | **cumple** | `MensajeriaConsola` registró 3 entregas, una para cada reserva. Las 6 boletas del evento tuvieron 0 códigos repetidos y 0 pares consecutivos al comparar los valores hexadecimales como enteros. La [composición](../../src/configuracion/adaptadores.py#L78) carga `GeneradorCodigosSeguro`. El [generador](../../src/adaptadores/salida/codigos/generador_codigos_seguro.py#L6) llama a `secrets.token_hex` con 16 bytes, equivalentes a 128 bits aleatorios por código. [Códigos y lectura](#cotejo-de-qr). |
| 10 | `10a` | **cumple** | Con `MENSAJERIA` apuntando a `MensajeriaConsola` se registró una entrega para `cu07-10a-r1@example.com`, con el nombre del evento, ambos códigos y el nombre y tamaño de cada adjunto. `mensajes.jsonl` tenía 0 líneas al terminar. [Códigos y lectura](#cotejo-de-qr). |
| 10 | `10b` | **cumple** | Se detuvo la aplicación, se cargó la segunda compra en la misma base y se reinició cambiando únicamente `MENSAJERIA` a `MensajeriaArchivo`. `mensajes.jsonl` pasó de 0 a 1 línea, dirigida a `cu07-10b-r1@example.com`, con el nombre del evento, ambos códigos y dos adjuntos con el mismo Base64 que en PostgreSQL. La consola registró 0 entregas de `10b`. `git status --short -- src` devolvió 0 archivos. [Códigos y lectura](#cotejo-de-qr). |
| 11 | `11` | **cumple** | Se agregó la clase temporal `MensajeriaValidacionCu07`, fuera del repositorio y disponible en `PYTHONPATH`. Implementó `ServicioMensajeria.enviar` para guardar destinatario, asunto, texto y adjuntos en `mensajes-validacion.jsonl`. Al elegirla con `MENSAJERIA`, su registro pasó de 0 a 1 línea para `cu07-11-r1@example.com`, con los dos códigos y dos adjuntos idénticos a los persistidos. La consola y `mensajes.jsonl` registraron 0 entregas. `git diff --exit-code HEAD -- src/hexagono/` terminó con código 0 y `git status --short -- src/hexagono/` devolvió 0 archivos. [Códigos y lectura](#cotejo-de-qr). |

Esta ejecución cubre la confirmación de CU-06 y la entrega de CU-07 a través del ciclo periódico de `main`. La invocación inmediata de los puertos de emisión y envío desde CU-06 queda pendiente de validar con la integración del [PR #478](https://github.com/yahirandresd/boleteria-eventos/pull/478). La parte de Carlos y la recuperación coordinada con Jesús se documentan por separado.

#### Cotejo de QR

**Cumple para las 12 boletas de `06`, `10a`, `10b` y `11`.** Se decodificó el Base64 de PostgreSQL a PNG y se leyeron las imágenes con ZXing (`zxing-cpp` 2.3.0). Cada PNG contenía un único QR cuyo texto coincidió exactamente con `boletas.codigo` y con el código mostrado en el mensaje. En `10b` y `11` también se leyeron los cuatro adjuntos de los mensajes y se verificó que su Base64 coincidiera con PostgreSQL. En `06` y `10a`, la consola mostró los códigos y los nombres de los adjuntos. Los QR de los escenarios 1, 2, 4, 7 y 8a se cotejan en la [revisión integrada](#cotejo-de-qr-en-la-revisión-integrada).

| Reserva | ID de boleta | Código en PostgreSQL y en el mensaje | Texto leído del QR |
|---|---:|---|---|
| `cu07-06-r1` | 1 | `e84cac65a04bd1136ad089c8d2c3bfd7` | `e84cac65a04bd1136ad089c8d2c3bfd7` |
| `cu07-06-r1` | 2 | `f91cea81bf2f3a16e9b25decdf68a73f` | `f91cea81bf2f3a16e9b25decdf68a73f` |
| `cu07-06-r2` | 3 | `b45e22059f2103c6b2b393abb5ba6258` | `b45e22059f2103c6b2b393abb5ba6258` |
| `cu07-06-r2` | 4 | `354e6e55a4b30c2e5cfc6f7090427c72` | `354e6e55a4b30c2e5cfc6f7090427c72` |
| `cu07-06-r3` | 5 | `a6b2b9be0727be5283320248d0ca2787` | `a6b2b9be0727be5283320248d0ca2787` |
| `cu07-06-r3` | 6 | `86c2d44859f9e55e9c40e1f1ccbf31c7` | `86c2d44859f9e55e9c40e1f1ccbf31c7` |
| `cu07-10a-r1` | 1 | `f78331bfd16002d4e81e5adbf8dd4540` | `f78331bfd16002d4e81e5adbf8dd4540` |
| `cu07-10a-r1` | 2 | `ff0401c4e3b1c4aa7c48600b7a4d3a69` | `ff0401c4e3b1c4aa7c48600b7a4d3a69` |
| `cu07-10b-r1` | 3 | `05e0ca73ddf444068a5f383c5c6a0d60` | `05e0ca73ddf444068a5f383c5c6a0d60` |
| `cu07-10b-r1` | 4 | `ef7e48906494950072b86d6e9d48b208` | `ef7e48906494950072b86d6e9d48b208` |
| `cu07-11-r1` | 1 | `39057127d86a0a1b033567ae390183a7` | `39057127d86a0a1b033567ae390183a7` |
| `cu07-11-r1` | 2 | `5c1c1ae32ac9af62aca8de6278871eff` | `5c1c1ae32ac9af62aca8de6278871eff` |

#### Cotejo de QR en la revisión integrada

Ejecución del **9 de diciembre de 2026** sobre `7b90a684187e7072208affced29b023e708299f3` (`origin/main`, ya con la invocación inmediata del [PR #478](https://github.com/yahirandresd/boleteria-eventos/pull/478)), con Python 3.12.5, las versiones de `requirements.txt` y PostgreSQL 18.7. Se usaron tres bases nuevas con `esquema.sql` y los datos del guion (con `numero_intento` 1 en cada pago), `PasarelaDiferida`, `MensajeriaArchivo` con un `mensajes.jsonl` por base y el reloj de validación del guion. Las confirmaciones se enviaron por `POST /confirmaciones-pago`.

| Escenario | Variante | Estado | Resultado observado |
|---|---|---|---|
| 1 | `01a` | **cumple** | Confirmación a las 10:05, HTTP 204. En la misma respuesta, sin esperar el ciclo: pago `aprobado`, reserva `pagada`, solicitud `completada`, 2 boletas de 40000 y un aviso de entrega `enviada` con 1 intento. |
| 1 | `01b` | **cumple** | Confirmación a las 10:11, con cupo suficiente, HTTP 204. Mismo resultado que `01a`, con el pago aprobado a las 10:11. Un mensaje. |
| 2 | `02a` | **cumple** | Boletas de 40000 y 40000. |
| 2 | `02b` | **cumple** | Boletas de 20000 y 40000, total 60000. |
| 4 | `04` | **cumple** | Tres confirmaciones a las 10:05, 10:06 y 10:07, todas HTTP 204. Después de cada una seguían las boletas 7 y 8 con los mismos códigos, un aviso de entrega con 1 intento y un mensaje para la reserva. |
| 7 | `07` | **cumple** | Con `MENSAJERIA_FALLA=si`, HTTP 204: pago `aprobado`, reserva `pagada`, 2 boletas emitidas, aviso de entrega `pendiente` con 1 intento y 0 mensajes. La consulta de CU-11 (`POST /consulta-reserva` con la reserva y el documento `1053000111`) devolvió HTTP 200 con la reserva pagada y los dos códigos. |
| 8 | `08a` | **cumple** | Se reinició con la misma base, el reloj a las 10:05 y la mensajería funcional. El ciclo de avisos dejó la entrega `enviada` con 2 intentos y escribió un mensaje. Las dos boletas conservaron su identificador y su código. |

Se decodificó el Base64 de cada boleta a PNG y se leyó con ZXing (`zxing-cpp` 3.2.1). **Cumple para las 12 boletas:** cada PNG contenía un único QR cuyo texto coincidió exactamente con `boletas.codigo`. Además, cada imagen coincidió con un adjunto del mensaje de su reserva y el texto de ese mensaje incluía el código. Los 6 mensajes tenían 2 adjuntos cada uno.

| Reserva | ID de boleta | Código en PostgreSQL y en el mensaje | Texto leído del QR |
|---|---:|---|---|
| `cu07-01a-r1` | 1 | `8a89101485f75d0de8d8bf2421576111` | `8a89101485f75d0de8d8bf2421576111` |
| `cu07-01a-r1` | 2 | `f7c4a9f9bf9d803b0b43bd1babd009f9` | `f7c4a9f9bf9d803b0b43bd1babd009f9` |
| `cu07-02a-r1` | 3 | `cee300f15e836946e3548bcb56f99b9f` | `cee300f15e836946e3548bcb56f99b9f` |
| `cu07-02a-r1` | 4 | `6beee2030b409c0e51e907ac784c4def` | `6beee2030b409c0e51e907ac784c4def` |
| `cu07-02b-r1` | 5 | `b00e77855127efd3a4691d46b766f21e` | `b00e77855127efd3a4691d46b766f21e` |
| `cu07-02b-r1` | 6 | `f1d772dc3d8ca5fc9faa0ca2ccdd6e62` | `f1d772dc3d8ca5fc9faa0ca2ccdd6e62` |
| `cu07-04-r1` | 7 | `d25085d86a1c3bc5f9c7fca20d1a54d7` | `d25085d86a1c3bc5f9c7fca20d1a54d7` |
| `cu07-04-r1` | 8 | `ee5e91f817b0ad4f37ce2ffee960c512` | `ee5e91f817b0ad4f37ce2ffee960c512` |
| `cu07-01b-r1` | 1 | `33beaf6454c47357999d1b468fdda97d` | `33beaf6454c47357999d1b468fdda97d` |
| `cu07-01b-r1` | 2 | `f43c2a99f8ad6e36d7604535330e50cc` | `f43c2a99f8ad6e36d7604535330e50cc` |
| `cu07-07-r1` | 1 | `288a440b573d13d2976898f69a2289a2` | `288a440b573d13d2976898f69a2289a2` |
| `cu07-07-r1` | 2 | `5c94dbfa2183991ae7239b88295efb3c` | `5c94dbfa2183991ae7239b88295efb3c` |

Los QR de los escenarios 5 y 13 no se repitieron aquí: necesitan sustituir el generador de códigos en una copia, como en la evidencia de Carlos.

### Evidencia de Carlos

Ejecución manual en la revisión `2f67abea6e2f5b97d549bdff02fed29c820e8bba`, con Python 3.12.16, las dependencias fijadas en `requirements.txt` y PostgreSQL 18.4. Se arrancaron dos aplicaciones FastAPI sobre bases temporales separadas, con `PasarelaDiferida`, `MensajeriaArchivo` sin fallos y el reloj del guion. Se agrupó por hora en bases independientes: las confirmaciones de las 10:05 en una base y las de las 10:11 en otra. Cada variante usó su propio evento y reserva. Ambas aplicaciones usaron el ciclo periódico de 30 segundos sin modificarlo.

En cada pago viable se observó, antes del ciclo, una reserva pagada con el pago aprobado, una solicitud `pendiente`, cero boletas y cero avisos de entrega. Tras el ciclo, la solicitud quedó `completada`. Los cinco mensajes de entrega incluyeron los códigos persistidos y dos adjuntos PNG cuyo Base64 coincidió con PostgreSQL. El cotejo del texto que contiene cada QR queda para el registro de Yahir.

| Escenario | Variante | Acción y resultado observado |
|---|---|---|
| 1 | `01a` | Confirmación a las 10:05, HTTP 204. Boletas 1 y 2, códigos diferentes, ambas emitidas. Un aviso de entrega `enviada` con 1 intento y un mensaje. |
| 1 | `01b` | Confirmación a las 10:11, HTTP 204, con cupo suficiente. Boletas 1 y 2 de la segunda base, códigos diferentes, ambas emitidas. Un aviso de entrega `enviada` con 1 intento y un mensaje. |
| 2 | `02a` | Confirmación a las 10:05, HTTP 204. Valores de las boletas 3 y 4: 40000 y 40000. Total 80000. |
| 2 | `02b` | Confirmación a las 10:05, HTTP 204. Valores de las boletas 5 y 6: 20000 y 40000. Total 60000. El descuento quedó aplicado solo a la primera. |
| 3 | `03` | Confirmación a las 10:11, HTTP 204, con un cupo libre. Se registró un reembolso y el pago quedó `reembolsado`. Se envió un aviso de `compra_incumplible`. Cero solicitudes de emisión, cero boletas y cero avisos o mensajes de entrega. |
| 4 | `04` | Tres confirmaciones a las 10:05, 10:06 y 10:07, todas HTTP 204. Quedaron las boletas 7 y 8, un aviso de entrega con 1 intento y un mensaje. Una cuarta confirmación a las 10:08, después del ciclo, dejó iguales las filas y el conteo de mensajes. |

Los escenarios 1–4 quedan registrados para el recorrido de `main` con recuperación periódica. Queda pendiente repetir los pasos que dependen de la invocación inmediata de Pago al integrar el [PR #478](https://github.com/yahirandresd/boleteria-eventos/pull/478). Los escenarios adicionales se registran a continuación.

#### Colisiones y reintentos de mensajería

Ejecución manual con Python 3.12.16 y PostgreSQL 18.4, sobre el commit `f901e67beefb79d3c148b3a11792843f8dd849a6` del [PR #478](https://github.com/yahirandresd/boleteria-eventos/pull/478). Se probó la invocación inmediata por HTTP y el ciclo real de 30 segundos. Las bases y los archivos de mensajes fueron temporales. En 5 y 13 se sustituyó únicamente el generador de códigos en la copia de validación. El código duplicado ya existía en una boleta emitida de un evento de control.

| Escenario | Acción y resultado observado |
|---|---|
| 5 | La segunda boleta recibió el código duplicado y se obtuvo otro. La compra dejó dos boletas emitidas, un aviso `enviada` con 1 intento y un mensaje con los dos adjuntos persistidos. |
| 7 | Con `MENSAJERIA_FALLA=si`, la confirmación devolvió HTTP 204. Pago `aprobado`, reserva `pagada`, dos boletas emitidas y un aviso `pendiente` con 1 intento. Cero mensajes de entrega escritos. Falta consultar las boletas desde CU-11. |
| 8a | Con una falla previa, se reinició conservando la base y la hora de prueba, con la mensajería funcional. El aviso pasó a `enviada` con 2 intentos. Se escribió un mensaje y los adjuntos coincidieron con los QR persistidos. Se conservaron los identificadores y códigos de ambas boletas. |
| 8b | Con la falla activa, el siguiente ciclo dejó el aviso `pendiente` con 2 intentos y cero mensajes. Se conservaron las mismas dos boletas. |
| 9 | El aviso pasó de `pendiente` con 4 intentos a `atencion_manual` con 5. Tras otro ciclo de 30 segundos, siguió en 5 sin escribir mensajes. El pago siguió aprobado y la reserva pagada, con las mismas dos boletas. Falta consultarlas desde CU-11. |
| 13 | Los tres intentos de la segunda boleta chocaron con un código existente. La respuesta HTTP fue 204, con pago aprobado, reserva pagada, solicitud pendiente y cero boletas, avisos o mensajes de entrega. Se reinició con la misma base, el reloj a las 10:05 y el generador real. El ciclo completó la solicitud, emitió dos boletas distintas y dejó un solo aviso `enviada` con 1 intento y un mensaje. |

#### Cancelación y concurrencia

Ejecución manual con los servicios de `main` en `006b7be1fab10954613a0e33344da63e2df623ad`, Python 3.12.16 y PostgreSQL 18.4 aislado. Se invocaron los servicios de Pago y Cancelación y las tareas periódicas directamente, sin pasar por el formulario de cancelación.

| Comprobación | Resultado observado |
|---|---|
| Escenario 12 | Antes de cancelar había dos boletas emitidas y un aviso de entrega pendiente con 1 intento. La cancelación conservó los códigos al anular ambas boletas. El siguiente ciclo dejó el aviso de entrega `descartada` con 1 intento y no envió boletas. El único mensaje fue el aviso de cancelación, sin adjuntos. |
| Escenario 14 | Antes de cancelar había un pago aprobado, una reserva pagada, una solicitud pendiente y cero boletas o avisos. Después de cancelar, la recuperación dejó la solicitud `descartada`, cero boletas y cero avisos o mensajes de entrega. El único mensaje fue el aviso de cancelación, sin adjuntos. |
| Dos envíos simultáneos | Las dos ejecuciones leyeron el mismo aviso pendiente antes de competir por su bloqueo, con conexiones independientes. Quedó un aviso `enviada` con 2 intentos, uno previo y uno nuevo. Se escribió una sola línea con dos adjuntos y se conservaron las mismas dos boletas. |

Los pendientes de estas comprobaciones se retomaron en la [validación de cierre en main](#validación-de-cierre-en-main).

## Validación de cierre en main

El 9 de diciembre de 2026 se ejecutaron los escenarios 1–14 y sus variantes sobre `main` (`a4a89d0`), con Python 3.12.5, FastAPI 0.165.0 y PostgreSQL 18.7 en un contenedor temporal. Cada variante usó su propia base creada con `src/datos/esquema.sql`. Las confirmaciones, consultas y cancelaciones pasaron por las rutas de la aplicación. Para observar los intentos por separado, se usaron las tareas periódicas que compone `main.py`. En los escenarios 8a y 13 se recreó la aplicación sobre la misma base y se observó el ciclo periódico. El reloj, el generador con colisiones y el adaptador de prueba se configuraron solo para esta ejecución. `git diff -- src` quedó vacío.

| Escenario | Resultado observado en `main` |
|---|---|
| 1 y 2 | Las cuatro variantes quedaron con solicitud completada, dos boletas y una entrega con un intento al responder la confirmación HTTP 204. Los valores fueron 40000 y 40000 para general, y 20000 y 40000 con descuento. |
| 3 | Cuando faltó cupo para la compra vencida, quedó el pago reembolsado y un aviso de compra incumplible. Cero boletas y cero avisos de entrega. |
| 4 | Tres confirmaciones de la misma referencia conservaron los dos identificadores, los dos códigos y un solo mensaje de entrega. |
| 5 | Se forzó un código que ya pertenecía a otra boleta. El generador lo reemplazó por uno libre y quedaron dos boletas con códigos distintos y un solo aviso de entrega. Se leyeron los dos QR. |
| 6 | Tres compradores de un mismo evento recibieron seis códigos distintos y no consecutivos. Se cotejaron los seis QR. El [generador seguro](../../src/adaptadores/salida/codigos/generador_codigos_seguro.py) usa 16 bytes aleatorios por código. |
| 7 y 8 | El primer fallo dejó las boletas consultables y el aviso pendiente con un intento. Con el proveedor recuperado, el segundo intento escribió un solo mensaje con las mismas boletas. Con la falla activa, el aviso siguió pendiente con dos intentos y cero mensajes. |
| 9 | El quinto fallo dejó el aviso en `atencion_manual`. Un ciclo adicional conservó el contador en cinco y el archivo siguió sin mensajes. CU-11 devolvió ambas boletas con sus mismos códigos y QR. Coincide con la [evidencia de CU-11 sobre main](../011-consultar-estado-reserva/validacion.md#repetición-en-main), integrada en el [#528](https://github.com/yahirandresd/boleteria-eventos/pull/528). |
| 10 y 11 | Se observó una entrega en consola, otra en archivo al cambiar solo `MENSAJERIA` y otra con el adaptador temporal seleccionado por configuración. Se conservaron los códigos y los adjuntos correspondientes. |
| 12 | La cancelación por HTTP anuló las dos boletas. El siguiente ciclo conservó el aviso de entrega como `descartada` con un intento. El único mensaje fue el aviso de cancelación, sin adjuntos de boletas. |
| 13 | Después de tres colisiones quedaron el pago aprobado y la solicitud pendiente, sin boletas ni avisos de entrega. Al recrear la aplicación con el generador habitual, el ciclo emitió dos boletas y envió un aviso. Se leyeron los dos QR. |
| 14 | Se canceló por HTTP antes de recuperar la emisión. La solicitud quedó `descartada`, sin boletas ni avisos de entrega. Se registró por separado el aviso de cancelación. |

### Cotejo final de QR

ZXing (`zxing-cpp` 3.2.1) leyó un solo QR por imagen. Los cuatro textos leídos coincidieron con `boletas.codigo` y los cuatro PNG coincidieron con los adjuntos de los mensajes de sus reservas.

| Escenario | ID de boleta | Código en PostgreSQL | Texto leído del QR |
|---|---:|---|---|
| 5 | 3 | `1f386253cf63509d32460866c0be991e` | `1f386253cf63509d32460866c0be991e` |
| 5 | 4 | `6ed7aee9c434dd49c72708f2c5eb6e7a` | `6ed7aee9c434dd49c72708f2c5eb6e7a` |
| 13 | 3 | `3d7b9935e37adc8f76d5cf7816ab7fe8` | `3d7b9935e37adc8f76d5cf7816ab7fe8` |
| 13 | 4 | `70d40972f66687e43a82e5f7745982e6` | `70d40972f66687e43a82e5f7745982e6` |

### Recuperación y concurrencia

En una base nueva, dos ejecuciones simultáneas de la tarea de emisión leyeron la misma solicitud pendiente. Quedó una solicitud completada, dos boletas y un solo aviso de entrega. En otra base, dos ejecuciones simultáneas leyeron el mismo aviso con un intento fallido previo. Se escribió una sola línea y el contador pasó de uno a dos. Se verificó que ambas ejecuciones leyeran la fila antes de competir por el bloqueo.

La interrupción del proceso justo después de confirmar Pago y antes de emitir se conserva como evidencia coordinada de [CU-06](../006-procesar-resultado-pago/validacion.md#recuperación-de-punta-a-punta-tras-reinicio-y-dos-reintentos-simultáneos), integrada en el [#345](https://github.com/yahirandresd/boleteria-eventos/pull/345).
