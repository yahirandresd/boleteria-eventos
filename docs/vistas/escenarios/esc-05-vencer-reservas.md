# ESC-05 · Vencer reservas

[CU-08](../../../specs/008-vencer-reservas/spec.md) · [EAC-05](../../drivers.md#6-escenarios-1)

La vigencia termina cuando la hora actual alcanza el vencimiento. Desde ese instante el cálculo de cupo excluye la reserva. La tarea periódica registra después el estado vencida en PostgreSQL.

## Secuencia de la actualización periódica

```mermaid
sequenceDiagram
    participant F as Ciclo de FastAPI
    participant T as TareaVencerReservas
    participant S as ServicioVencerReservas
    participant U as UnidadDeTrabajo
    participant H as Reloj
    participant R as RepositorioReservas
    participant P as PostgreSQL

    Note over F: La primera revisión se inicia al arrancar
    loop Mientras la aplicación esté activa
        F->>T: ejecutar en un hilo
        T->>S: ejecutar()
        S->>U: Entrar a la unidad de trabajo
        U->>P: Abrir transacción
        S->>H: ahora()
        H-->>S: Hora actual en Colombia
        S->>R: marcar_vencidas(ahora)
        R->>P: UPDATE de vigentes con vencimiento menor o igual a ahora
        P-->>R: Actualización ejecutada
        R-->>S: Regresa el control
        S->>U: confirmar()
        U->>P: COMMIT
        S-->>T: Fin de la pasada
        T-->>F: Regresa el control
        Note over F: Espera hasta 30 segundos o recibe señal de apagado
    end
```

Si una pasada falla antes de confirmar, la unidad de trabajo revierte la transacción. El ciclo registra el error y vuelve a intentar la operación en la siguiente pasada. Una reserva pagada queda fuera del filtro del UPDATE. Si una reserva tiene un pago pendiente, la tarea puede vencer la reserva y el registro de pago conserva su estado.

## Ejemplo de la demostración

Con el reloj controlable en las 10:00, una reserva por dos boletas ocupa dos de los diez cupos de la localidad del ejemplo de CU-08. A las 10:09:59 quedan ocho cupos. Al adelantar ese mismo reloj a las 10:10:00, una nueva consulta debe mostrar diez cupos. La siguiente pasada de la tarea guarda el estado vencida.

## Referencias

- [ADR-008: reloj y vencimiento](../../adr/ADR-008-reloj-y-vencimiento.md)
- [Ciclo periódico de la aplicación](../../../src/main.py)
- [Servicio de vencimiento](../../../src/hexagono/aplicacion/servicio_vencer_reservas.py)
- [Repositorio de reservas en PostgreSQL](../../../src/adaptadores/salida/persistencia/repositorio_reservas_postgresql.py)
