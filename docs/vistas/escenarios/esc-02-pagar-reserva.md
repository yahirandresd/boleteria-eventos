# ESC-02 · Pagar reserva

[Especificación de CU-05](../../../specs/005-pagar-reserva/spec.md) · [Plan de CU-05](../../../specs/005-pagar-reserva/plan.md)

Flujo de CU-05 en la iteración 1, contrastado con los servicios de pago y la [validación de los 13 escenarios](../../../specs/005-pagar-reserva/validacion.md).

```mermaid
sequenceDiagram
    actor C as Comprador
    participant W as Adaptador web
    participant S as PagarReserva
    participant U as UnidadDeTrabajo y repositorios
    participant H as Reloj
    participant G as GeneradorCodigos
    participant P as PasarelaPago
    participant R as ProcesarResultadoPago

    C->>W: Enviar identificador de reserva y documento
    W->>S: ejecutar(SolicitudPago)
    S->>U: Abrir transacción y buscar la reserva con su evento
    S->>H: ahora()
    H-->>S: Hora actual
    S->>S: Validar documento, venta y vigencia
    opt Reserva válida
        S->>U: Consultar si hay un intento pendiente
    end
    alt Reserva inexistente o inválida, o intento pendiente
        S->>U: Cerrar la transacción sin confirmar
        S-->>W: ErrorPago
        W-->>C: Mostrar motivo del rechazo
    else Intento permitido
        S->>G: Generar referencia
        G-->>S: Referencia del pago
        S->>U: Guardar pago pendiente y confirmar
        Note over S,U: El índice único parcial protege frente a intentos simultáneos
        S->>P: cobrar con referencia y monto en pesos enteros
        alt Resultado pendiente o sin respuesta en 10 segundos
            S-->>W: Pago pendiente
            W-->>C: Mostrar mensaje de espera
        else Aprobación o rechazo inmediato
            P-->>S: Referencia y resultado
            S->>R: Procesar el resultado inmediato
            R->>U: Abrir otra transacción y localizar el pago y el evento
            R->>U: Bloquear fila del evento y volver a leer el pago por referencia
            alt Resultado ya aplicado
                R->>U: Cerrar sin cambios
            else Rechazo
                R->>U: Guardar pago rechazado y confirmar
            else Aprobación
                R->>H: ahora()
                H-->>R: Hora actual
                alt Reserva vigente y evento sin iniciar
                    R->>U: Guardar pago aprobado y reserva pagada, y confirmar
                else Reserva vencida o evento iniciado
                    R->>U: Cerrar sin aplicar la aprobación
                end
            end
            R-->>S: Estado resultante
            S-->>W: ResultadoPago
            W-->>C: Mostrar estado y mensaje de espera si sigue pendiente
        end
    end
```

La transacción inicial termina antes de llamar a la pasarela. El procesamiento inmediato usa otra transacción. Un rechazo conserva el vencimiento original de la reserva. Según el alcance del plan para la iteración 1, una aprobación recibida al alcanzar el vencimiento o el inicio del evento deja el pago pendiente y conserva el estado de la reserva. La confirmación posterior y el eventual reembolso se documentan en CU-06.

## Referencias

- [ADR-005: persistencia](../../adr/ADR-005-persistencia.md)
- [ADR-006: integración de pasarelas](../../adr/ADR-006-integracion-pasarelas.md)
- [ADR-008: reloj y vencimiento](../../adr/ADR-008-reloj-y-vencimiento.md)
