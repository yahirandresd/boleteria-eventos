# ESC-06 · Cancelar evento

Borrador de arquitectura para CU-09. El catálogo identifica al organizador como actor y establece que la cancelación afecta reservas, reembolsos y notificaciones.

```mermaid
sequenceDiagram
    actor O as Organizador
    participant W as Adaptador web
    participant C as CancelarEvento
    participant A as Puerto PasarelaPago
    participant P as Pasarela original

    O->>W: Solicitar cancelación
    W->>C: Ejecutar CancelarEvento
    Note over C: Evaluar el estado del evento y las compras afectadas
    opt Compras que requieren reembolso
        C->>A: Solicitar reembolso con la referencia original
        A->>P: Reembolsar por el mismo medio de pago
        alt Reembolso confirmado
            P-->>A: Confirmación
        else Reembolso fallido
            Note over C: Registrar reembolso pendiente para reintento
        end
    end
    Note over C: Notificar a los compradores afectados según CU-09
```

El catálogo requiere contemplar un evento sin ventas, un evento ya cancelado y un pago que sigue pendiente cuando se cancela. Si luego llega una aprobación para un evento cancelado, la regla S-07 exige reembolsar y notificar. Ese resultado posterior corresponde a CU-06.

CU-09 debe precisar la transición de cada reserva y boleta, los límites de las transacciones y cuándo se envía cada aviso. El diagrama describe las interacciones conocidas a nivel de caso de uso.

- [Catálogo de casos de uso](../../drivers.md)
- [Regla S-07](../../vision.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-006: integración de pasarelas](../../adr/ADR-006-integracion-pasarelas.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
