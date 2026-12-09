# Validación de CU-09 · Cancelar evento

- Fecha de ejecución en Colombia · 9 de diciembre de 2026.
- Código verificado · `11a256a` en `main`. Los escenarios 5 y 6 y la doble cancelación se ejecutaron sobre `7b90a68`, con el mismo código de aplicación.
- Entorno · Windows, Python 3.12, FastAPI 0.165.0 servido por Uvicorn y PostgreSQL 18.0.
- **Estado:** cumplen los escenarios 5, 6 y las dos variantes del 8 asignados a Jesús.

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
