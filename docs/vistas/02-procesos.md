# Vista de procesos

Esta vista describe la ejecución concurrente de la aplicación web y la tarea de vencimiento. Se basa en los casos [CU-04 Reservar boletas](../../specs/004-reservar-boletas/spec.md) y [CU-08 Vencer reservas](../../specs/008-vencer-reservas/spec.md).

```mermaid
flowchart LR
    B["Navegador"] -->|POST /reserva| W
    subgraph P["Proceso web"]
        W["Adaptador web"] --> R["Servicio ReservarBoletas"]
        L["Ciclo de vida de FastAPI"] --> T["Tarea periódica"]
        T --> V["Servicio VencerReservas"]
    end
    R -->|Transacción de reserva| DB["PostgreSQL"]
    V -->|Transacción de vencimiento| DB
```

## Peticiones de reserva y concurrencia

El adaptador web invoca el servicio de reserva. El servicio valida los datos y consulta el SIA antes de abrir la transacción. Dentro de la unidad de trabajo, bloquea la fila del evento, consulta el reloj, verifica la venta y calcula el cupo por localidad y el límite por comprador. Si cumple las reglas, guarda la reserva y confirma la transacción. Si la rechaza antes de confirmar, la unidad de trabajo revierte la transacción.

Si dos peticiones intentan reservar para el mismo evento, la segunda espera a que la primera libere el bloqueo. Con el aislamiento READ COMMITTED, la consulta de reservas posterior al bloqueo ve los cambios ya confirmados. Esto permite decidir quién obtiene la última boleta sin venderla dos veces. Las peticiones para eventos distintos bloquean filas distintas.

## Vencimiento en segundo plano

FastAPI inicia la tarea periódica durante el arranque. La tarea ejecuta una primera revisión y espera hasta 30 segundos después de cada intento antes de iniciar el siguiente. Ejecuta el trabajo de base de datos en un hilo para evitar bloquear el bucle asíncrono. Si una revisión falla, registra el error y vuelve a intentarlo en el siguiente ciclo. Durante el apagado la aplicación señala la detención y espera a que termine la tarea.

En cada revisión, el servicio abre su propia transacción, consulta el mismo puerto Reloj que usa el servicio de reserva y cambia a vencidas las reservas vigentes cuya hora de vencimiento ya se alcanzó. El cálculo de cupo ya excluye una reserva cuya vigencia terminó aunque la tarea periódica todavía no haya actualizado su estado.

## Pago de una reserva (CU-05)

La web recibe el pago en `POST /pago`. `PagarReserva` guarda el intento como pendiente y confirma la primera transacción antes de llamar a la pasarela. Un índice único parcial impide dos intentos pendientes para la misma reserva. La llamada a la pasarela ocurre fuera de esa transacción. Si la pasarela deja el pago pendiente o no responde en diez segundos, la aplicación informa al comprador que debe esperar.

`ProcesarResultadoPago` aplica una aprobación o un rechazo inmediato en una segunda transacción. Bloquea la fila del evento y vuelve a consultar el pago por referencia para evitar aplicar el resultado dos veces. Si la aprobación llega cuando la reserva ya venció o el evento ya inició, el pago queda pendiente. El [diagrama ESC-02](escenarios/esc-02-pagar-reserva.md) detalla esta secuencia. La [validación de CU-05](../../specs/005-pagar-reserva/validacion.md) registra los trece escenarios ejecutados.

## Referencias

- [ADR-001: estilo arquitectónico](../adr/ADR-001-estilo-arquitectonico.md)
- [ADR-005: persistencia y bloqueo del evento](../adr/ADR-005-persistencia.md)
- [ADR-008: reloj y vencimiento](../adr/ADR-008-reloj-y-vencimiento.md)
- [Composición y ciclo de vida](../../src/main.py)
