# Plan: 006 Procesar resultado del pago

Base: [especificación aprobada de CU-06](spec.md), [vista de desarrollo](../../docs/vistas/03-desarrollo.md) y [DT-01 y DT-05](../../docs/arquitectura.md). El caso completa el procesamiento diferido que quedó pendiente en CU-05.

## Decisiones aplicables

| ADR | Aplicación |
|---|---|
| ADR-001, ADR-002 | El servicio vive en el núcleo. El adaptador web FastAPI traduce la confirmación a un DTO y delega en el mismo puerto de entrada que usa CU-05. |
| ADR-004, ADR-005 | PostgreSQL y SQLAlchemy Core detrás de repositorios. Pago, reserva y aviso pendiente se coordinan mediante UnidadDeTrabajo. La fila del evento serializa las decisiones que afectan el cupo. |
| ADR-006, ADR-007 | Se conserva ProcesarResultadoPago como entrada única. PasarelaPago, mediante EnrutadorPasarelas, usa la pasarela del cobro original aunque cambie la activa. |
| ADR-008 | Reloj determina vigencia y cierre de venta. El reloj controlable permite reproducir las confirmaciones tardías. |
| ADR-010, ADR-011 | Los fallos de reembolso quedan registrados y se reintentan con el límite de DT-05. Se valida manualmente con pasarelas simuladas y datos reproducibles en PostgreSQL. |

## Componentes

| Capa | Componentes | Escenarios |
|---|---|---|
| Entrada y aplicación | Reutilizar ProcesarResultadoPago, SolicitudProcesarResultadoPago, ResultadoProcesarPago y ServicioProcesarResultadoPago. Mantener la invocación de PagarReserva y agregar el adaptador web de confirmaciones. | 1–10 |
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
6. La implementación debe coordinar las confirmaciones concurrentes con la tarea periódica para que no envíen el mismo reembolso simultáneamente. Antes de implementar el reintento, acordar con el equipo qué garantía ofrece el adaptador cuando la pasarela procesa el reembolso pero se pierde su respuesta. La referencia original debe conservarse en todos los intentos.

## Dependencias y validación

- **CU-05 y CU-08:** reutilizar el flujo de pago inmediato, el enrutador de pasarelas, el reloj y el vencimiento existente. Verificar que el pago inmediato sigue funcionando tras extender el servicio.
- **CU-07:** acordar la coordinación entre la persistencia del pago y la emisión recuperable antes de validar de punta a punta los escenarios 1, 2, 5 y 8. La emisión, los QR y el envío de boletas pertenecen a CU-07.
- **CU-09:** los escenarios de cancelación consumen una reserva ya anulada. La operación que cancela eventos y anula reservas pertenece a CU-09.
- Registrar posteriormente evidencia manual de los diez escenarios en validacion.md. Para repetición, verificar el número de efectos además del estado. Para rechazo y referencia desconocida, comprobar que no haya cambios indebidos. Para reembolso pendiente, verificar el aviso único, el reintento por la pasarela original y que la reserva conserva su estado.
