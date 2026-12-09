# Validación manual de CU-11 · Consultar estado de la reserva

Estado: **evidencia de la rama candidata y de la repetición en main**. Primera ejecución: Se usó el commit `9196a2d` del [PR #522](https://github.com/yahirandresd/boleteria-eventos/pull/522), PostgreSQL 18.4 temporal y Python 3.12.16 con las dependencias del proyecto.

Se inició FastAPI con la composición de esa rama y se consultó por HTTP. Se suspendieron las tareas periódicas durante esta ejecución para comparar las filas antes y después sin interferencia. Los estados de partida se cargaron con datos ficticios. Para 8 y 9, ambos intentos tuvieron la misma hora de creación y el segundo tuvo un consecutivo mayor y un identificador que ordenaba antes que el primero. Los estados de reembolso de 11 se prepararon directamente en la base.

| Escenario | Resultado observado |
|---|---|
| 1 | Reserva vigente y pago pendiente. Sin boletas. |
| 2 | Reserva vigente, pago rechazado y vencimiento a las 10:10 de Colombia. |
| 3 | A las 10:10 exactas, la pantalla mostró la reserva vencida y el pago pendiente. La fila de la reserva conservó su estado previo. |
| 4 | Reserva pagada y dos boletas visibles. Los códigos y los QR mostrados coincidieron con los persistidos. Se comprobó con un aviso pendiente tras un fallo y con un aviso en atención manual tras cinco fallos. |
| 5 | Reserva anulada y sin boletas visibles. |
| 6 y 10 | Reserva inexistente, documento incorrecto y ambos casos de datos faltantes produjeron el mismo HTML de rechazo sin mostrar datos de la reserva. |
| 7 | Reserva vigente, sin intentos de pago y sin boletas. |
| 8 | Con dos intentos empatados en hora, se mostró solo el segundo, pendiente. |
| 9 | Con dos intentos empatados en hora, se mostró solo el segundo, aprobado, y las dos boletas correspondientes. |
| 11 | En las dos variantes se mostró la reserva vencida sin boletas. El último pago se mostró como «Reembolso en trámite» o «reembolsado», según el caso. |

El formulario inicial respondió y las 15 consultas coincidieron con lo esperado. Las filas de reservas, pagos, boletas y notificaciones coincidieron antes y después de consultar.

Para la comprobación compartida de CU-07 (escenarios 7 y 9), se usó el servicio real de avisos con `MensajeriaArchivo` y `MENSAJERIA_FALLA=si`. En la primera reserva el aviso quedó `pendiente` con 1 intento. En la segunda quedó `atencion_manual` con 5 intentos. No se escribió ningún mensaje y CU-11 presentó las dos boletas de cada reserva.

## Repetición en main

En el commit `737d972` de `main`, con Python 3.12.16 y PostgreSQL 18.4 aislado, se verificó el formulario y se repitieron las 15 variantes por HTTP. Se detuvieron las tareas automáticas durante la observación para comparar las filas antes y después. Las consultas conservaron las filas de reservas, pagos, boletas y notificaciones.

Para los escenarios 7 y 9 de CU-07, se partió de dos reservas con pagos pendientes y se enviaron dos confirmaciones reales a `POST /confirmaciones-pago`. Ambas devolvieron HTTP 204, completaron su solicitud de emisión y crearon dos boletas. Con `MensajeriaArchivo` y `MENSAJERIA_FALLA=si`, la primera entrega quedó `pendiente` con 1 intento y la segunda llegó a `atencion_manual` con 5 después de invocar cuatro reintentos del servicio. El archivo de mensajería no se creó. En las dos reservas, `POST /consulta-reserva` devolvió los dos códigos y el Base64 de los QR tal como quedaron en PostgreSQL.

## Empates registrados por el flujo de Pago

Sobre `main` en `737d972`, con Python 3.12.16 y PostgreSQL 18.4 temporal, se repitieron las 15 variantes de consulta. Para los escenarios 8 y 9 se cargaron reservas sin pagos y se mantuvo fijo el reloj controlable a las 10:05 del 10 de diciembre de 2026, hora de Colombia. En cada reserva se inició un pago mediante `POST /pago` con la pasarela diferida, se confirmó su rechazo en `POST /confirmaciones-pago` y se inició un segundo pago en la misma hora.

- **8:** PostgreSQL registró los intentos 1 y 2 con la misma hora de creación. La consulta mostró el segundo como pendiente, con la reserva vigente y sin boletas.
- **9:** PostgreSQL volvió a registrar los intentos 1 y 2 con la misma hora. Se confirmó la aprobación del segundo y la consulta lo mostró como aprobado, con la reserva pagada y las dos boletas. Los códigos y el Base64 de los QR coincidieron con las filas persistidas. En ambas consultas quedó fuera el estado rechazado del primer intento.
- Se compararon las filas de reservas, pagos, boletas y notificaciones antes y después de las consultas y quedaron iguales.

## Reembolso por aprobación tardía sin cupo

Escenario 11 ejecutado en `main` (`f17317b`), con PostgreSQL 18.4 aislado y Python 3.12.16. Se inició el pago por `POST /pago` a las 10:05. Después se preparó una reserva de control que ocupó uno de los dos cupos de General. A las 10:11 se ejecutó la tarea de vencimiento y se envió la aprobación por `POST /confirmaciones-pago` (HTTP 204).

Se usó una variante local de la pasarela diferida que hace fallar el primer reembolso y delega en la pasarela simulada del proyecto cuando se habilita la recuperación. Con la falla activa, el primer intento dejó el pago en `reembolso_pendiente`. Después se habilitó la devolución y se invocó directamente la tarea real de reintentos.

| Momento | PostgreSQL | Resultado de la consulta HTTP |
|---|---|---|
| Después del fallo | `reembolso_pendiente`, 1 intento, 0 devoluciones, reserva vencida y 0 boletas. | Mostró «Reembolso en trámite», reserva vencida y ninguna boleta. |
| Después del reintento | `reembolsado`, 2 intentos, 1 devolución, reserva vencida y 0 boletas. El pago conservó el consecutivo 1. | Mostró «reembolsado», reserva vencida y ninguna boleta. |

Las dos consultas devolvieron HTTP 200 y dejaron sin cambios las filas de reservas, pagos, boletas, notificaciones, solicitudes de emisión y devoluciones.

## Consulta tras cancelar desde la web

Se ejecutó el escenario 5 con el código de `main` en `6f13fd4`, Python 3.12.16 y PostgreSQL 18.4 temporal. La aplicación de pruebas montó el router real de CU-09 con la sesión firmada, CancelarEvento y los adaptadores de PostgreSQL. El montaje se hizo solo en la copia de validación, porque T-23 de CU-09 (#403) sigue pendiente en la revisión probada. La cookie de demostración la creó SesionOrganizador para esta ejecución.

1. Se inició y confirmó un pago por HTTP. La consulta del comprador mostró la reserva pagada y las dos boletas con QR.
2. El POST de cancelación sin sesión devolvió 303 a /ingreso. Con sesión y sin confirmación, el POST redirigió al formulario. Ninguna de esas llamadas cambió las filas.
3. El GET con sesión mostró la confirmación. El POST con sesión y confirmacion=si devolvió 200 y mostró «Evento cancelado». En PostgreSQL quedaron la reserva y las dos boletas anuladas, el pago reembolsado y una sola devolución.
4. La consulta posterior devolvió 200 y mostró «anulada», sin códigos ni QR. Se compararon las filas antes y después de consultar y no hubo cambios.

La [T-10 #337](https://github.com/yahirandresd/boleteria-eventos/issues/337) sigue abierta hasta repetir el escenario 5 con la ruta montada en la aplicación del proyecto mediante [T-23 #403](https://github.com/yahirandresd/boleteria-eventos/issues/403).
