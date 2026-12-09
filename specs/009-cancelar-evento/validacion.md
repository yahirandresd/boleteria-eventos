# Validación de CU-09 · Cancelar evento

- Fecha de ejecución en Colombia · 9 de diciembre de 2026.
- Código verificado · `11a256a` en `main`. Los escenarios 5 y 6 y la doble cancelación se ejecutaron sobre `7b90a68`, con el mismo código de aplicación.
- Entorno · Windows, Python 3.12, FastAPI 0.165.0 servido por Uvicorn y PostgreSQL 18.0.
- **Estado:** cumplen los 14 escenarios. Jesús registró 5, 6 y 8, Carlos registró 10–12 y Yahir registró 1–4, 7, 9, 13 y 14.

## Preparación

Apliqué `src/datos/esquema.sql` en un esquema temporal. Usé un evento publicado por escenario, con localidad General y boletas de 40.000 pesos. Preparé compras aprobadas para los escenarios 5 y 6, y una reserva vigente de dos boletas con el pago de 80.000 pesos `pago-demo-06` pendiente para la variante de confirmación del escenario 8.

Usé el reloj controlable, una sesión de organizador y `MensajeriaArchivo`. La pasarela inmediata quedó activa. Configuré la pasarela que falla en el primer reembolso para el escenario 5, y registré las pasarelas originales inmediata y diferida para las dos compras del escenario 6. Para las repeticiones del escenario 8 registré el orden en que los servicios adquirieron el bloqueo de la fila del evento y qué servicio invocó el reembolso, sin cambiar los archivos de la aplicación.

## Resultados observados

| Escenario | Acción | Resultado observado |
|---|---|---|
| 5. Fallo y reintento | Confirmé la cancelación desde el formulario y esperé el ciclo periódico. | HTTP 200. El pago quedó `reembolso_pendiente` con un intento, ningún desembolso y un aviso de reembolso en trámite. El ciclo lo dejó `reembolsado` con dos intentos y un solo desembolso. Se conservó el mismo aviso. |
| 6. Pasarela original | Cancelé un evento con dos compras aprobadas, de 80.000 y 40.000 pesos. | HTTP 200. Se confirmaron ambos reembolsos con un intento por compra. La pasarela diferida recibió la referencia de 40.000 pesos aunque la inmediata seguía activa. Se envió un aviso por compra. |
| 8. Cancelación antes de la reserva | Envié en paralelo la cancelación y una solicitud de una boleta de General. | La cancelación ganó y devolvió HTTP 200. La reserva devolvió HTTP 400, «El evento no está a la venta». El evento quedó cancelado y no se creó una reserva. |
| 8. Reserva antes de la cancelación | Repetí la carrera dejando que `ServicioReservarBoletas` adquiriera primero el bloqueo del evento. | Ambos POST devolvieron HTTP 200. La reserva se creó y CU-09 la anuló. El evento quedó cancelado y no quedaron reservas vigentes. |
| 8. Confirmación de pago y cancelación | Envié en paralelo la cancelación y la confirmación de `pago-demo-06`. En la repetición observé que CU-06 adquirió primero el bloqueo y aprobó el pago. | Confirmación HTTP 204 y cancelación HTTP 200. **CU-09 invocó el reembolso** y PostgreSQL registró un único desembolso de 80.000 pesos, con un intento. El evento quedó cancelado y la reserva anulada. La solicitud de emisión quedó descartada. No se generaron boletas ni aviso de entrega. Solo quedó el aviso de cancelación, enviado. |
| Comprobación adicional. Dos cancelaciones | Envié dos POST de cancelación al mismo evento con una compra aprobada. | Una solicitud devolvió HTTP 200 y la otra HTTP 400, «El evento ya está cancelado». Quedaron un desembolso, un aviso de cancelación y ninguna reserva vigente. |

Eliminé los esquemas temporales y los archivos de mensajería al terminar.

## Escenarios 10–12 · Mensajería durante la cancelación

Carlos Soto ejecutó los tres escenarios en `main` (`a4a89d0`), con Python 3.12.16, FastAPI servido por Uvicorn y una base PostgreSQL 18.4 temporal. En cada escenario se usó un evento publicado distinto, se reservaron dos cupos de General y se pagaron 80.000 pesos por HTTP con la pasarela simulada. Los tres POST de cancelación se confirmaron desde una sesión válida del organizador y devolvieron HTTP 200. En los tres, PostgreSQL registró el evento `cancelado`, la reserva y ambas boletas anuladas y un solo reembolso aplicado.

| Escenario | Preparación y evidencia | Resultado |
|---|---|---|
| 10 · Falla al avisar de la cancelación | Después del pago y de una entrega correcta, se activó `MENSAJERIA_FALLA=si`. La cancelación y el reembolso se completaron. El aviso de cancelación quedó `pendiente` con 1 intento y el archivo de mensajes no cambió. | Cumple |
| 11 · Descarte de una entrega pendiente | Se activó el fallo antes del pago para dejar la entrega `pendiente` con 1 intento. Se desactivó el fallo antes de cancelar. La entrega quedó `descartada` con el mismo intento. Tras esperar un ciclo periódico, conservó ese estado y el único mensaje al comprador fue el aviso de cancelación, sin adjuntos. | Cumple |
| 12 · Envío por el adaptador configurado | Se pagó con `MensajeriaConsola` y se reinició la aplicación con `MENSAJERIA` apuntando a `MensajeriaArchivo`, conservando la base. La cancelación produjo una línea en `mensajes.jsonl` con el aviso, el importe de 80.000 pesos y cero adjuntos. En PostgreSQL quedó `enviada` con 1 intento. Las huellas de los archivos de `src/` fueron idénticas antes y después del cambio de configuración. | Cumple |

## Escenarios 1–4, 7, 9, 13 y 14 · Cambio de estado y acceso

Yahir Rangel ejecutó las doce variantes sobre `main` (`a540bcf`), con Python 3.12.5, FastAPI 0.165.0 y PostgreSQL 18.7 en un contenedor temporal. Cada variante tuvo un evento en su propia base, inicializada con `src/datos/esquema.sql`. Se usó el reloj controlable en hora de Colombia, `MensajeriaArchivo` y una cuenta ficticia de organizador creada con el verificador scrypt del proyecto. Las cancelaciones se enviaron por HTTP con `POST /cancelacion-evento`. Se compararon en PostgreSQL los eventos, reservas, boletas, pagos, reembolsos y avisos antes y después de cada operación. Los pagos de prueba se asociaron a la pasarela diferida mientras la inmediata estaba activa.

| Escenario | Estado inicial y acción | Resultado observado |
|---|---|---|
| 1 · Compra pagada | Confirmé `pago-demo-06` a las 10:02 y verifiqué dos boletas emitidas. Cancelé el evento publicado a las 10:04. | HTTP 200. El evento quedó `cancelado`, salió de la cartelera y su detalle público devolvió 404. La reserva pasó de `pagada` a `anulada` y las dos boletas quedaron en estado `anulada` con sus códigos intactos. La pasarela diferida recibió una sola solicitud con la referencia original de 80.000 pesos. PostgreSQL registró un desembolso y el pago `reembolsado` con un intento. Se agregó un aviso al contacto con el nombre del evento, la invalidez de las boletas y el importe reembolsado. La pantalla mostró 1 reembolso solicitado y 0 pendientes. |
| 2 · Eventos sin ventas | Cancelé por separado un evento `publicado` y uno `borrador`, a las 10:04. | Ambos respondieron HTTP 200, quedaron `cancelado` y no aparecieron en la cartelera. Cero reservas, boletas, reembolsos y avisos. La pantalla mostró 0 reembolsos solicitados y 0 pendientes. |
| 3 · Reserva vigente sin pago | Cancelé un evento publicado con una reserva vigente de dos boletas y sin intento de pago. El comprador intentó pagar y reservar otro cupo. | La reserva quedó `anulada`. El pago devolvió HTTP 400, «La venta del evento cerró», y el intento de reserva devolvió HTTP 400, «El evento no está a la venta». No se crearon reservas, pagos, boletas, reembolsos ni avisos adicionales. |
| 4 · Pago pendiente y reserva vigente | Cancelé a las 10:04. Después envié dos veces la misma aprobación de `pago-demo-06`. Consulté la reserva antes y después desde CU-11. | CU-09 dejó la reserva `anulada` y el pago `pendiente`, con cero reembolsos y avisos. Tras la aprobación tardía, CU-06 registró un solo reembolso y un solo aviso de compra incumplible. CU-11 mostró `anulada` en ambas consultas. Cero boletas. |
| 4 · Pago pendiente y reserva vencida | Repetí con la reserva ya `vencida`, a las 10:12. | CU-09 conservó `vencida` y dejó el pago `pendiente`, con cero reembolsos y avisos. La aprobación tardía se reembolsó una vez y CU-06 envió un aviso. Repetirla no produjo otro desembolso ni otro mensaje. CU-11 mantuvo `vencida`. Cero boletas. |
| 7 · Cancelación rechazada | Intenté cancelar un evento ya cancelado, otro exactamente a las 19:00 y un identificador inexistente. | Tres HTTP 400 con los motivos «El evento ya está cancelado», «El evento ya inició» y «El evento no existe». La comparación antes y después dejó idénticos los estados y conteos de reservas, boletas, pagos, reembolsos y avisos en las tres variantes. |
| 9 · Acceso sin sesión | Con una compra pagada y boletas emitidas, envié GET y POST de cancelación sin cookie y con la firma de la cookie alterada. | Cuatro HTTP 303 a `/ingreso`. El evento siguió `publicado`, la reserva `pagada` y las boletas en estado `emitida`. No se agregaron reembolsos ni avisos. |
| 13 · Un minuto antes del inicio | Cancelé a las 18:59 del 20 de diciembre un evento publicado que iniciaba a las 19:00. | HTTP 200. El evento quedó `cancelado` y dejó de aparecer en cartelera. Cero reembolsos y avisos. |
| 14 · Sin confirmación | Abrí el formulario de un evento con compra pagada, volví por «No cancelar» y envié además un POST sin `confirmacion=si`. | El GET mostró el formulario con HTTP 200, y el POST devolvió HTTP 303 a la confirmación. El evento siguió `publicado`, la reserva `pagada` y las boletas en estado `emitida`. El pago, los reembolsos y los avisos conservaron los valores previos. |
