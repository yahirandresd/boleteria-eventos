# Plan: 006 Procesar resultado del pago

Base: [especificación aprobada de CU-06](spec.md), [vista de desarrollo](../../docs/vistas/03-desarrollo.md) y [DT-01 y DT-05](../../docs/arquitectura.md). El caso completa el procesamiento diferido que quedó pendiente en CU-05.

## Decisiones aplicables

| ADR | Aplicación |
|---|---|
| ADR-001, ADR-002 | El servicio vive en el núcleo. El adaptador web FastAPI traduce la confirmación a un DTO y delega en el mismo puerto de entrada que usa CU-05. |
| ADR-004, ADR-005 | PostgreSQL y SQLAlchemy Core detrás de repositorios. Pago, reserva y aviso pendiente se coordinan mediante UnidadDeTrabajo. La fila del evento serializa las decisiones que afectan el cupo. |
| ADR-006, ADR-007 | Se conserva ProcesarResultadoPago como entrada única. PasarelaPago, mediante EnrutadorPasarelas, usa la pasarela del cobro original aunque cambie la activa. |
| ADR-008 | Reloj determina vigencia y cierre de venta. El reloj controlable permite reproducir las confirmaciones tardías. |
| ADR-010, ADR-011 | Los fallos de reembolso quedan registrados y se reintentan según ADR-010. DT-05 aplica a notificaciones agotadas. Se valida manualmente con pasarelas simuladas y datos reproducibles en PostgreSQL. |

## Componentes

| Capa | Componentes | Escenarios |
|---|---|---|
| Entrada y aplicación | Reutilizar ProcesarResultadoPago, SolicitudProcesarResultadoPago, ResultadoProcesarPago y ServicioProcesarResultadoPago. Mantener la invocación de PagarReserva y agregar el adaptador web de confirmaciones: `POST /confirmaciones-pago` recibe `referencia` y `resultado` definitivo (`aprobado` o `rechazado`) y arma el DTO existente. | 1–10 |
| Dominio | Pago, EstadoPago, Reserva y Evento. Extender las transiciones necesarias para aprobar una reserva vencida viable y registrar un reembolso, respetando las invariantes del dominio. Reutilizar las reglas de cupo, límite y descuento de CU-04. | 1–6, 8–10 |
| Puertos de salida | RepositorioEventos, RepositorioReservas, RepositorioPagos, UnidadDeTrabajo, Reloj y PasarelaPago. Incorporar RepositorioNotificaciones según la vista de desarrollo para persistir el aviso pendiente. | 1–10 |
| Persistencia y adaptadores | Repositorios PostgreSQL de pagos, reservas y notificaciones, esquema versionado, EnrutadorPasarelas y tarea periódica de reintentos. La composición se configura en main.py. | 1–10 |
| Integración con CU-07 | Coordinar la emisión mediante EntregarBoletas por cada pago aprobado viable. La implementación de emisión y entrega queda en CU-07. | 1, 2, 5, 8 |

## Flujo y consistencia

1. Recibir la referencia y el resultado definitivo desde CU-05 o desde la web. Ignorar una referencia desconocida, sin escrituras ni efectos externos.
2. Cargar el pago y su reserva, bloquear la fila del evento y releer los estados antes de decidir. Aplicar el primer resultado. Una repetición no genera nuevas boletas, avisos ni solicitudes de reembolso. Un rechazo posterior a una aprobación no la revierte.
3. Ante un rechazo inicial, actualizar el pago y conservar el vencimiento original. Ante una aprobación con reserva vigente y venta abierta, confirmar pago y reserva juntos. Si venció y el evento sigue a la venta, recalcular cupo, límite y descuento bajo el mismo bloqueo antes de aprobar. Excluir la propia reserva del recálculo cuando corresponda. En ambos caminos viables, coordinar con CU-07 una sola emisión incluso si la confirmación se repite o si falla el proceso después de guardar el pago.
4. Si no se puede cumplir la compra, conservar la reserva vencida o anulada y registrar que el pago requiere reembolso. La aprobación posterior a un rechazo también requiere devolver el cobro, sin cambiar la reserva por ese intento. Registrar una sola intención de reembolso y un solo aviso de la incidencia por referencia.
5. Solicitar el reembolso mediante la pasarela original fuera de la transacción que bloquea el evento. Registrar la confirmación en una transacción corta. Si falla, mantener reembolso pendiente y dejar que la tarea periódica lo reintente. El aviso debe indicar que está en trámite si sigue pendiente y no se repite cuando se confirma.
6. Coordinar la confirmación y la tarea periódica para evitar solicitudes simultáneas. El contrato de reembolso exige idempotencia por referencia original: las pasarelas simuladas deben efectuar un solo reembolso aunque se repita la solicitud. Si la pasarela reembolsó pero se perdió la respuesta, el reintento con la misma referencia reconoce el reembolso ya aplicado y permite confirmar el estado local sin un segundo desembolso.

## Datos

- **Pagos.** Reutilizar la tabla `pagos` y los estados existentes `reembolso_pendiente` y `reembolsado`. Persistir `reembolso_pendiente` antes de llamar a la pasarela: marca que el pago ya fue registrado para devolución y permite recuperarlo tras un fallo. Solo pasar a `reembolsado` al confirmar la devolución. Registrar los intentos de reembolso para seguimiento. Hasta que la pasarela confirme la devolución, el pago conserva el estado pendiente de reembolso. El límite de intentos y la atención manual de DT-05 corresponden a los avisos. Reutilizar la referencia original y su asociación en `pasarelas_por_referencia`.
- **Avisos.** Agregar una tabla de notificaciones pendientes detrás de `RepositorioNotificaciones`. Guardar la referencia del pago, el tipo de aviso, el destinatario, el contenido, el estado de envío y el contador de intentos. Una clave única por referencia y tipo identifica el aviso de compra incumplible. Conservar el registro en estado enviado para que una confirmación repetida o un reembolso confirmado más tarde no vuelva a encolarlo.
- **Reservas.** Guardar la transición de `vencida` a `pagada` en la tabla `reservas` solo si la compra tardía es viable bajo el bloqueo del evento (escenario 2). Si no se puede cumplir, se conserva el estado `vencida` o `anulada`.

## Dependencias y validación

- **CU-05 y CU-08:** reutilizar el flujo de pago inmediato, el enrutador de pasarelas, el reloj y el vencimiento existente. Verificar que el pago inmediato sigue funcionando tras extender el servicio.
- **CU-07:** acordar la coordinación entre la persistencia del pago y la emisión recuperable antes de validar de punta a punta los escenarios 1, 2, 5 y 8. La emisión, los QR y el envío de boletas pertenecen a CU-07.
- **CU-09:** los escenarios de cancelación consumen una reserva ya anulada. La operación que cancela eventos y anula reservas pertenece a CU-09.
- Registrar posteriormente evidencia manual de los diez escenarios en validacion.md. Para repetición, verificar el número de efectos además del estado. Para rechazo y referencia desconocida, comprobar que no haya cambios indebidos. Para reembolso pendiente, verificar el aviso único, el reintento por la pasarela original y que la reserva conserva su estado. Simular una devolución aplicada cuya respuesta se pierde, reiniciar la aplicación y reintentar con la misma referencia. Comprobar un solo desembolso y que el pago local pasa a reembolsado al recibir la confirmación.

## Fuera de alcance

- Emitir boletas, generar sus QR y entregarlas (CU-07). CU-06 coordina la emisión cuando la compra es viable.
- Cancelar eventos y anular reservas como parte de la cancelación (CU-09).
- Conciliar automáticamente los pagos consultando la pasarela si nunca llega la confirmación (DT-01).
