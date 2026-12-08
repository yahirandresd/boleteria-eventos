# ESC-03 · Procesar resultado del pago

## Alcance

Secuencia de arquitectura basada en la [especificación aprobada de CU-06](../../../specs/006-procesar-resultado-pago/spec.md) y el [plan integrado de CU-06](../../../specs/006-procesar-resultado-pago/plan.md). CU-05 usa el mismo puerto de entrada para un resultado inmediato. La secuencia muestra la entrada web de una confirmación posterior.

```mermaid
sequenceDiagram
    participant P as Pasarela de pago
    participant W as Adaptador web de confirmaciones
    participant S as ProcesarResultadoPago
    participant U as UnidadDeTrabajo
    participant D as PostgreSQL
    participant B as EntregarBoletas (CU-07)
    participant A as Puerto PasarelaPago

    P->>W: Enviar referencia y resultado
    W->>S: Procesar confirmación
    S->>U: Abrir unidad de trabajo y buscar pago por referencia
    U->>D: Consultar pago
    D-->>U: Pago o referencia desconocida
    U-->>S: Resultado de la búsqueda
    alt Referencia desconocida
        S->>U: Cerrar sin cambios
    else Pago conocido
        S->>U: Cargar reserva, bloquear evento y releer estados
        U->>D: Bloquear fila del evento (SELECT FOR UPDATE) y releer
        D-->>U: Estados actuales y datos del evento
        U-->>S: Pago, reserva y evento
        alt Aprobación posterior a un rechazo
            S->>U: Registrar reembolso pendiente y aviso pendiente único
            U->>D: Guardar pago y aviso mediante RepositorioNotificaciones
            S->>U: Confirmar y liberar bloqueo
        else Resultado ya aplicado o rechazo posterior a una aprobación
            S->>U: Cerrar sin cambios
        else Primer resultado rechazado
            S->>U: Guardar rechazo sin alterar el vencimiento
            S->>U: Confirmar y liberar bloqueo
        else Primer resultado aprobado
            S->>S: Comprobar vigencia, venta abierta, cupo, límite y descuento
            alt Compra viable
                S->>U: Guardar pago aprobado y reserva pagada
                S->>U: Confirmar y liberar bloqueo
                S->>B: Coordinar una sola emisión por el pago
            else Compra incumplible
                S->>U: Registrar reembolso pendiente y aviso pendiente único
                U->>D: Guardar pago y aviso mediante RepositorioNotificaciones
                S->>U: Confirmar y liberar bloqueo
            end
        end
        opt Esta confirmación registró un nuevo reembolso
            S->>A: Solicitar devolución con la referencia original
            A->>P: Reembolsar por la pasarela del cobro
            alt Reembolso confirmado
                P-->>A: Confirmar devolución
                A-->>S: Reembolso confirmado
                S->>U: Guardar reembolsado en una transacción corta
            else Reembolso fallido o aún sin confirmar
                A-->>S: Reembolso pendiente
                Note over S,U: Mantener pendiente para reintento según ADR-010
            end
            Note over S,U: Un solo aviso, con reembolso en trámite si sigue pendiente
        end
    end
```

Una aprobación tardía solo paga una reserva vencida si la venta sigue abierta y la compra respeta el cupo, el límite por comprador y el descuento. Si la compra es incumplible, la reserva conserva su estado vencido o anulado. Una aprobación posterior a un rechazo devuelve el cobro sin volver a aplicar la compra.

La solicitud a la pasarela ocurre después de liberar el bloqueo del evento. La tarea periódica reintenta los reembolsos pendientes. Al confirmar uno más tarde, se actualiza el pago sin crear un segundo aviso. La llamada a CU-07 representa la coordinación funcional de la emisión. El mecanismo para recuperar una emisión interrumpida queda en la revisión conjunta de los planes de CU-06 y CU-07.

## Referencias

- [Catálogo y atributos de calidad](../../drivers.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-005: persistencia](../../adr/ADR-005-persistencia.md)
- [ADR-006: integración de pasarelas](../../adr/ADR-006-integracion-pasarelas.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
