# Vista de procesos

El proceso web atiende solicitudes HTTP mientras ejecuta ciclos periódicos de vencimiento, recuperación de emisiones, envío de avisos y reintento de reembolsos. Los servicios conservan el estado de cada operación en PostgreSQL.

```mermaid
flowchart LR
    B["Navegador"] -->|HTTP| W
    C["Confirmación simulada"] -->|POST /confirmaciones-pago| W
    subgraph P["Proceso web"]
        W["Adaptador web"] --> S["Reserva, pago y cancelación"]
        L["Ciclo de vida de FastAPI"] --> V["Vencimiento"]
        L --> R["Reintento de reembolsos"]
        L --> E["Recuperación de emisiones y envío de avisos"]
    end
    S --> DB["PostgreSQL"]
    V --> DB
    R --> DB
    E --> DB
```

## Peticiones de reserva y concurrencia

El adaptador web invoca el servicio de reserva. El servicio valida los datos y consulta el SIA antes de abrir la transacción. Dentro de la unidad de trabajo, bloquea la fila del evento, consulta el reloj, verifica la venta y calcula el cupo por localidad y el límite por comprador. Si cumple las reglas, guarda la reserva y confirma la transacción. Si la rechaza antes de confirmar, la unidad de trabajo revierte la transacción.

Si dos peticiones intentan reservar para el mismo evento, la segunda espera a que la primera libere el bloqueo. Con el aislamiento READ COMMITTED, la consulta de reservas posterior al bloqueo ve los cambios ya confirmados. Esto permite decidir quién obtiene la última boleta sin venderla dos veces. Las peticiones para eventos distintos bloquean filas distintas.

## Trabajo periódico

FastAPI inicia tres ciclos concurrentes durante el arranque. Uno vence reservas, otro reintenta reembolsos y el tercero recupera emisiones y luego procesa los avisos pendientes. Cada ciclo ejecuta una primera pasada, delega las operaciones bloqueantes a hilos y espera 30 segundos entre pasadas. Si una tarea falla, registra el error y vuelve a ejecutarla en la siguiente pasada. Al apagar, FastAPI señala la detención y espera a que finalicen los ciclos.

| Tarea | Qué recupera o actualiza |
|---|---|
| [Vencimiento de reservas](escenarios/esc-05-vencer-reservas.md) | Usa el mismo puerto Reloj que la reserva y actualiza las reservas vigentes cuyo plazo terminó. El cálculo de cupo ya excluye una reserva expirada aunque todavía no se haya actualizado su estado. |
| [Recuperación de emisiones](escenarios/esc-04-emitir-boletas.md) | Retoma solicitudes de emisión persistidas como pendientes. Confirma las boletas y el aviso de entrega en una transacción. Si la compra fue anulada antes de emitir, descarta la solicitud. |
| [Envío de avisos](escenarios/esc-04-emitir-boletas.md) | Envía los avisos pendientes con la mensajería configurada. Tras cinco intentos fallidos, el aviso queda en atención manual. Una entrega descartada queda fuera de los reintentos. |
| [Reintento de reembolsos](escenarios/esc-03-resultado-pago.md) | Retoma pagos en `reembolso_pendiente` y solicita la devolución por la pasarela original, con la misma referencia. Guarda la confirmación al completarse la devolución. |

## Pago de una reserva (CU-05)

La web recibe el pago en `POST /pago`. `PagarReserva` guarda el intento como pendiente y confirma la primera transacción antes de llamar a la pasarela. Un índice único parcial impide dos intentos pendientes para la misma reserva. La llamada a la pasarela ocurre fuera de esa transacción. Si la pasarela deja el pago pendiente o no responde en diez segundos, la aplicación informa al comprador que debe esperar.

El [diagrama ESC-02](escenarios/esc-02-pagar-reserva.md) detalla el inicio del pago. La respuesta inmediata y el `POST /confirmaciones-pago` comparten `ProcesarResultadoPago`. [Validación de CU-05](../../specs/005-pagar-reserva/validacion.md)

## Confirmación de pago, emisión y cancelación

`ProcesarResultadoPago` bloquea la fila del evento y relee el pago y la reserva antes de aplicar una aprobación. Una compra viable actualiza el pago y la reserva y persiste la solicitud de emisión en la misma transacción. La aplicación intenta emitir después de confirmar esa transacción. Si una aprobación tardía ya no se puede cumplir, guarda el reembolso pendiente y su aviso antes de intentar la devolución. [ESC-03 · Resultado del pago](escenarios/esc-03-resultado-pago.md)

La cancelación usa el mismo bloqueo del evento. Actualiza el evento, anula las reservas y boletas que correspondan y deja registrados los reembolsos y avisos pendientes. Después de confirmar la transacción, solicita las devoluciones e intenta enviar los avisos. Los ciclos periódicos retoman el trabajo pendiente. [ESC-06 · Cancelar evento](escenarios/esc-06-cancelar-evento.md)

## Referencias

- [ADR-001: estilo arquitectónico](../adr/ADR-001-estilo-arquitectonico.md)
- [ADR-005: persistencia y bloqueo del evento](../adr/ADR-005-persistencia.md)
- [ADR-008: reloj y vencimiento](../adr/ADR-008-reloj-y-vencimiento.md)
- [Composición y ciclo de vida](../../src/main.py)
