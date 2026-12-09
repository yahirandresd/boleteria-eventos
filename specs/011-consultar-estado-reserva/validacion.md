# Validación manual de CU-11 · Consultar estado de la reserva

- Fecha de cierre de la validación · 9 de diciembre de 2026, hora de Colombia.
- Código verificado · `main` en `737d972` para las 15 variantes, en `f17317b` para el reembolso por aprobación tardía y en `7b90a68` para la cancelación con la ruta oficial.
- Entorno · FastAPI por HTTP, Python 3.12.16 y PostgreSQL 18.4 temporal.
- Resultado · **Los 11 escenarios cumplen en main**. La consulta conservó las filas observadas en PostgreSQL. Evidencia de [T-10 #337](https://github.com/yahirandresd/boleteria-eventos/issues/337).

## Preparación

1. Inicializar una base aislada con el esquema de la revisión que se va a verificar y cargar reservas y pagos ficticios según el escenario.
2. Usar el reloj controlable con hora de Colombia. Para el vencimiento exacto, consultar a las 10:10 del 10 de diciembre de 2026. Para los empates, mantener el reloj a las 10:05 mientras se registran ambos pagos.
3. Abrir `GET /consulta-reserva` y enviar identificador y documento por `POST /consulta-reserva`. Comparar las filas de reservas, pagos, boletas y notificaciones antes y después. En la repetición de las 15 variantes se suspendieron los ciclos periódicos durante la comparación para aislar el efecto de la consulta.

## Repetición en main

| Escenario | Acción y resultado observado |
|---|---|
| 1 · Pago pendiente | La consulta mostró la reserva vigente y el pago pendiente, sin boletas. |
| 2 · Pago rechazado | Mostró la reserva vigente, el pago rechazado y el vencimiento a las 10:10 de Colombia. |
| 3 · Vencimiento exacto | A las 10:10 mostró la reserva vencida y el pago pendiente. La fila de la reserva conservó su estado previo. |
| 4 · Boletas tras fallar el envío | La reserva se mostró pagada con dos boletas tanto con el aviso pendiente como en atención manual. Los códigos y los QR coincidieron con PostgreSQL. |
| 5 · Reserva anulada | Después de reservar y pagar dos cupos, el organizador canceló el evento desde la ruta oficial. La consulta devolvió HTTP 200 con la reserva anulada y el pago reembolsado, sin códigos ni QR. |
| 6 · Identificación ausente o incorrecta | Se consultó una reserva inexistente, una reserva con documento incorrecto y dos solicitudes con un dato vacío. Las respuestas omitieron el estado de la reserva, sus pagos y las boletas. |
| 7 · Sin intentos de pago | Mostró la reserva vigente, sin intentos ni boletas. |
| 8 · Empate con reintento pendiente | Con dos pagos creados a la misma hora, mostró solo el segundo, pendiente, con la reserva vigente y sin boletas. |
| 9 · Empate con reintento aprobado | Con dos pagos creados a la misma hora, mostró solo el segundo, aprobado, y las dos boletas de la reserva pagada. Sus códigos y el Base64 de los QR coincidieron con PostgreSQL. |
| 10 · Mensaje uniforme | La reserva inexistente y el documento incorrecto produjeron el mismo HTML de rechazo y no revelaron datos. El mismo HTML se observó con los datos faltantes del escenario 6. |
| 11 · Reembolso por aprobación tardía | Las dos consultas devolvieron HTTP 200 y mostraron la reserva vencida sin boletas. Antes del reintento, el pago se mostraba como «Reembolso en trámite». Después figuró como reembolsado. |

### Boletas con avisos pendientes o en atención manual

Para los escenarios 7 y 9 de CU-07, se enviaron dos confirmaciones a `POST /confirmaciones-pago` con `MensajeriaArchivo` y `MENSAJERIA_FALLA=si`. Ambas devolvieron HTTP 204, completaron su solicitud de emisión y crearon dos boletas por reserva. La primera entrega quedó `pendiente` con un intento. La segunda llegó a `atencion_manual` con cinco intentos después de cuatro reintentos del servicio. No se creó el archivo de mensajes. En las dos reservas, la consulta devolvió los códigos y el Base64 de los QR persistidos.

### Cancelación desde la ruta oficial

En `7b90a68`, que incorpora el [PR #535](https://github.com/yahirandresd/boleteria-eventos/pull/535), se usaron la composición normal de FastAPI y la pasarela inmediata de demostración. Antes de cancelar, la consulta mostró la reserva pagada y sus dos boletas. El organizador inició sesión por `POST /ingreso`. Los intentos sin sesión o sin confirmación redirigieron y conservaron los datos. El POST con sesión y `confirmacion=si` devolvió HTTP 200. En PostgreSQL quedaron el evento cancelado, la reserva y las dos boletas anuladas, y el intento de pago 1 reembolsado con una sola devolución. Las consultas anteriores y posteriores conservaron las filas de eventos, localidades, reservas, pagos, boletas, notificaciones, solicitudes de emisión, devoluciones y rutas de pasarela.

### Empate de intentos registrados por el flujo de Pago

Con la pasarela diferida, se inició cada primer pago por `POST /pago`, se confirmó su rechazo por `POST /confirmaciones-pago` y se inició el segundo sin adelantar el reloj. PostgreSQL registró los consecutivos 1 y 2 con la misma hora. Se dejó pendiente el segundo pago del escenario 8 y se confirmó el del 9. En ambos casos quedó fuera de la consulta el intento rechazado.

### Reproducir el fallo de reembolso del escenario 11

La ejecución en `f17317b` usó una variante temporal de `PasarelaDiferida`. Conservó el cobro pendiente y, mientras el fallo estaba activo, rechazó el reembolso antes de registrar la devolución. Al desactivar el fallo, delegó al método real de la pasarela. Para reproducir ese comportamiento, guarda este módulo como `pasarela_validacion_cu11.py` en una carpeta temporal incluida en `PYTHONPATH`:

```python
from pathlib import Path

from adaptadores.salida.pagos.pasarela_diferida import PasarelaDiferida
from hexagono.errores.error_pago import ErrorPago


class PasarelaValidacionCu11(PasarelaDiferida):
    def reembolsar(self, referencia: str) -> None:
        if Path(__file__).with_name("fallar_reembolso").exists():
            raise ErrorPago("Fallo simulado antes de registrar la devolución.")
        super().reembolsar(referencia)
```

1. Crea el archivo vacío `fallar_reembolso` junto al módulo antes de arrancar FastAPI. Configura `PASARELAS` y `PASARELA_ACTIVA` con la ruta `pasarela_validacion_cu11.PasarelaValidacionCu11`. Usa una base nueva para que el pago quede asociado a esa pasarela desde su creación.
2. Prepara una reserva de dos boletas con vencimiento a las 10:10 en General, con aforo 2. A las 10:05 inicia su pago por `POST /pago`. Prepara otra reserva vigente que ocupe un cupo de General después de vencer la primera.
3. A las 10:11 ejecuta el vencimiento y envía la aprobación del pago original a `POST /confirmaciones-pago` (HTTP 204). Para comprobar el estado con exactamente un intento, pausa la tarea periódica de reembolsos en la copia de validación o toma la lectura antes de su siguiente ciclo. Consulta con el documento del comprador y comprueba `reembolso_pendiente`, un intento, cero devoluciones, reserva vencida y cero boletas.
4. Retira el archivo `fallar_reembolso` sin cambiar la pasarela registrada para el pago. En la ejecución se invocó directamente la tarea real de reintentos después de habilitar la devolución. Si se usa el ciclo periódico, espera la siguiente ejecución y comprueba `reembolsado`, dos intentos, una devolución y el consecutivo 1. La reserva sigue vencida y sin boletas. Las dos consultas conservaron las filas observadas.
