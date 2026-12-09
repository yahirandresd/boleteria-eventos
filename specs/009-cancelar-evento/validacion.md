# Validación manual de CU-09

**Estado:** cumplen los escenarios 5, 6 y las dos variantes del 8 asignados a Jesús. T-24 reúne también la evidencia de Yahir y Carlos.

## Comprobación adicional · Dos cancelaciones simultáneas

**Resultado del servicio: cumple.** Validé el commit 2430e31 del [#515](https://github.com/yahirandresd/boleteria-eventos/pull/515) en PostgreSQL 18.0 con la pasarela inmediata simulada y MensajeriaArchivo.

Preparé un evento publicado con una reserva pagada de dos boletas, una entrega pendiente y otra reserva vigente con pago pendiente. Inicié en paralelo dos solicitudes de cancelación contra el mismo evento y la misma base. Una canceló el evento y solicitó un reembolso, sin pendientes. La otra rechazó la operación porque el evento ya estaba cancelado.

PostgreSQL conservó el evento cancelado, las dos reservas y las dos boletas anuladas, el pago aprobado reembolsado con un intento y el otro pago pendiente sin intentos. Quedó un solo desembolso por la referencia original. El aviso de entrega quedó descartado y la mensajería registró un solo aviso de cancelación enviado con «Se reembolsan 80.000 pesos». Se eliminaron el esquema y el archivo temporal.

La prueba invocó el servicio de aplicación. La sección de la aplicación principal registra también esta comprobación mediante HTTP.

## Escenario 5 · Fallo y reintento del reembolso

**Resultado del servicio: cumple.** En PostgreSQL 18.0 con el servicio del #515 (2430e31), cancelé a las 10:05 un evento con una compra pagada de 80.000 pesos. La pasarela original de T-19 falló antes de desembolsar. El evento quedó cancelado, la reserva y las dos boletas anuladas, el pago en reembolso pendiente con un intento y cero desembolsos. MensajeriaArchivo registró un solo aviso con el reembolso de 80.000 pesos en trámite.

A las 10:20 ejecuté la tarea periódica y el procesador de avisos. El pago quedó reembolsado con dos intentos y un solo desembolso. El archivo conservó exactamente el mismo aviso.

## Escenario 6 · Reembolso por la pasarela original

**Resultado del servicio: cumple.** Cancelé otro evento con una compra de 80.000 pesos de la pasarela inmediata y otra de 40.000 de la diferida. Dejé activa la inmediata. Observé el despacho a las dos pasarelas reales simuladas: cada una recibió una sola llamada con la referencia original que había cobrado.

PostgreSQL registró dos pagos reembolsados con un intento cada uno y dos desembolsos. Las dos reservas y las tres boletas quedaron anuladas. MensajeriaArchivo registró dos avisos, uno al contacto de cada reserva y con su monto confirmado. Eliminé los datos y el archivo aislados al terminar.

Esta ronda verificó los escenarios 5 y 6 y la comprobación adicional de dos cancelaciones. La sección siguiente de pruebas HTTP registra el montaje aislado del router.


## Comprobación de la plantilla web

Rendericé con Jinja2 la plantilla de cancelación del [#514](https://github.com/yahirandresd/boleteria-eventos/pull/514), revisión c73e8cb. El formulario de búsqueda prepara un GET y el de confirmación un POST con el identificador del evento y confirmacion=si. Para el escenario 5 se mostró el aviso de reembolso en trámite y los conteos de uno solicitado y uno pendiente. Para el escenario 6 se mostraron dos solicitados y cero pendientes. Ante el rechazo de la segunda cancelación se mostró el motivo y desapareció el botón de confirmación.

Esto comprueba la plantilla con el contexto que espera recibir.


## Regresión con el consecutivo de intentos

Repetí la prueba adicional de dos cancelaciones desde el servicio integrado en main (19554bb) con el esquema de PostgreSQL 18 del #519. Registré con el repositorio real dos intentos de la compra pagada a la misma hora y un intento de otra reserva vigente. Con dos cancelaciones simultáneas se aplicó una sola cancelación. Quedaron un desembolso y un aviso enviado. El intento rechazado conservó el consecutivo 1, el reembolsado conservó el 2 y el pago pendiente de la otra reserva conservó el 1. Las dos boletas quedaron anuladas. Eliminé el esquema y el archivo de mensajes de la prueba.


## Escenarios 5 y 6 y doble cancelación en una aplicación aislada

Monté el router real del [#527](https://github.com/yahirandresd/boleteria-eventos/pull/527) (96b0c10) en una aplicación FastAPI de prueba con sesión firmada, el servicio real de cancelación y PostgreSQL 18.0. La prueba usó un esquema y un archivo de mensajería temporales. El GET mostró el formulario de confirmación. El POST sin sesión o sin confirmación devolvió HTTP 303 y mantuvo el pago aprobado.

- Escenario 5: el POST confirmado devolvió HTTP 200 y mostró el reembolso en trámite. El ciclo periódico confirmó la devolución con dos intentos y conservó el único mensaje de cancelación.
- Escenario 6: el formulario mostró dos reembolsos solicitados y cero pendientes. Los pagos quedaron reembolsados y cada comprador recibió un aviso con su importe, 80.000 o 40.000 pesos. La comprobación anterior desde el servicio verificó el despacho a cada pasarela original.
- Comprobación adicional: dos POST simultáneos devolvieron HTTP 200 y HTTP 400. La segunda respuesta mostró que el evento ya estaba cancelado. El pago se reembolsó con un intento y quedó un solo desembolso y un solo aviso de cancelación para esa compra.

En total quedaron cuatro desembolsos y cuatro avisos de cancelación enviados para cuatro compras. Eliminé el esquema y el archivo temporal. La sección siguiente registra la repetición con el montaje de T-23.

El #527 se integró en main mediante el commit 35e95b1. En main (2d6416b), el archivo cancelacion_evento.py coincide con el del router probado. En esa revisión todavía se usó el montaje aislado. El #535 incorporó después la composición oficial.

## Escenarios 5 y 6 y doble cancelación desde la aplicación principal

Repetí los escenarios 5 y 6 y la doble cancelación en `main` (7b90a68, integración del #535), con Uvicorn, PostgreSQL 18.0 y `MensajeriaArchivo`. Usé un esquema temporal con el esquema oficial, eventos publicados y pagos de prueba. Renové la sesión del organizador después de adelantar el reloj de demostración. El GET de cada evento abrió el formulario de confirmación y cada cancelación se envió mediante un POST confirmado a la ruta montada por T-23.

| Escenario | Resultado |
|---|---|
| 5 · Fallo y reintento | HTTP 200. La primera devolución dejó el pago en `reembolso_pendiente`, con un intento, cero desembolsos y un aviso de reembolso en trámite. El ciclo periódico de la aplicación registró `reembolsado` con dos intentos y un solo desembolso. El aviso se conservó sin un segundo envío. |
| 6 · Pasarela original | HTTP 200. Se confirmaron dos devoluciones, de 80.000 y 40.000 pesos, con un intento y un desembolso por compra. Con la pasarela inmediata activa, observé que la diferida recibió la referencia de la compra que tenía asignada. Salió un aviso para cada compra. |
| Comprobación adicional · Dos cancelaciones simultáneas | Dos POST concurrentes devolvieron HTTP 200 y HTTP 400. El rechazo indicó que el evento ya estaba cancelado. PostgreSQL registró un solo desembolso y un solo aviso, y las dos reservas quedaron anuladas. Ninguna quedó vigente. |

En total quedaron tres eventos cancelados, siete boletas anuladas y cuatro avisos enviados. Eliminé el esquema temporal y el archivo de mensajería.

## Escenario 8 · Cancelación concurrente con reserva o confirmación de pago

Ejecuté ambas variantes en `main` (11a256a), con Uvicorn, PostgreSQL 18.0, `MensajeriaArchivo` y un esquema temporal nuevo. Cada variante usó un evento publicado distinto. La cancelación se confirmó desde el formulario con sesión. Una barrera del cliente lanzó las dos solicitudes de cada variante en paralelo.

| Variante | Respuestas HTTP | Resultado en PostgreSQL |
|---|---|---|
| Cancelación y reserva de una boleta de General | `POST /cancelacion-evento` devolvió 200. `POST /reserva` devolvió 400, «El evento no está a la venta». | Evento cancelado y cero reservas para ese evento. |
| Cancelación y confirmación del pago pendiente `pago-demo-06` | `POST /cancelacion-evento` devolvió 200. `POST /confirmaciones-pago` devolvió 204. | Evento cancelado, reserva anulada y pago reembolsado por 80.000 pesos. Quedaron un intento, un desembolso con la referencia original y cero boletas válidas. Se registró un aviso de cancelación enviado. |

Eliminé el esquema temporal y el archivo de mensajería al terminar.

## Escenarios 10–12 · Mensajería durante la cancelación

Carlos Soto ejecutó los tres escenarios en `main` (`a4a89d0`), con Python 3.12.16, FastAPI servido por Uvicorn y una base PostgreSQL 18.4 temporal. En cada escenario se usó un evento publicado distinto, se reservaron dos cupos de General y se pagaron 80.000 pesos por HTTP con la pasarela simulada. Los tres POST de cancelación se confirmaron desde una sesión válida del organizador y devolvieron HTTP 200. En los tres, PostgreSQL registró el evento `cancelado`, la reserva y ambas boletas anuladas y un solo reembolso aplicado.

| Escenario | Preparación y evidencia | Resultado |
|---|---|---|
| 10 · Falla al avisar de la cancelación | Después del pago y de una entrega correcta, se activó `MENSAJERIA_FALLA=si`. La cancelación y el reembolso se completaron. El aviso de cancelación quedó `pendiente` con 1 intento y el archivo de mensajes no cambió. | Cumple |
| 11 · Descarte de una entrega pendiente | Se activó el fallo antes del pago para dejar la entrega `pendiente` con 1 intento. Se desactivó el fallo antes de cancelar. La entrega quedó `descartada` con el mismo intento. Tras esperar un ciclo periódico, conservó ese estado y el único mensaje al comprador fue el aviso de cancelación, sin adjuntos. | Cumple |
| 12 · Envío por el adaptador configurado | Se pagó con `MensajeriaConsola` y se reinició la aplicación con `MENSAJERIA` apuntando a `MensajeriaArchivo`, conservando la base. La cancelación produjo una línea en `mensajes.jsonl` con el aviso, el importe de 80.000 pesos y cero adjuntos. En PostgreSQL quedó `enviada` con 1 intento. Las huellas de los archivos de `src/` fueron idénticas antes y después del cambio de configuración. | Cumple |
