# ESC-03 · Procesar resultado del pago

## Alcance

Borrador de arquitectura para CU-06, basado en EAC-04 y los ADR-006 y ADR-010. El catálogo mantiene pendiente la especificación de CU-06. La secuencia representa las interacciones y resultados que ya están documentados.

```mermaid
sequenceDiagram
    participant P as Pasarela de pago
    participant W as Adaptador web de confirmaciones
    participant S as ProcesarResultadoPago
    participant A as Puerto PasarelaPago

    P->>W: Enviar referencia y resultado del pago
    W->>S: Entregar confirmación
    alt Resultado ya aplicado
        Note over S: La repetición queda sin efecto
    else Pago rechazado
        Note over S: Aplicar el rechazo
    else Pago aprobado
        S->>S: Comprobar si la compra todavía se puede cumplir
        alt Compra viable
            Note over S: Aplicar la aprobación una sola vez
        else Compra incumplible
            S->>A: Solicitar reembolso con la referencia original
            A->>P: Reembolsar por la pasarela del cobro
            Note over S: Notificar al comprador
        end
    end
```

El catálogo distingue aprobaciones a tiempo y tardías. Para la confirmación tardía, se debe comprobar el cupo y si el evento ya inició. El catálogo también exige cubrir la cancelación del evento, el límite por comprador y la repetición del descuento. Si el reembolso falla, el ADR-010 establece que queda pendiente y se reintenta.

EAC-04 exige que una confirmación repetida produzca un solo juego de boletas por pago, que ninguna reserva se pague dos veces y que las compras incumplibles tengan un reembolso solicitado y aviso al comprador.

## Pendientes de especificación

La especificación de CU-06 debe precisar el orden de las comprobaciones, qué se persiste en cada transacción y cómo se coordina el aviso con el reembolso y sus reintentos. El diagrama deja esas decisiones abiertas.

## Referencias

- [Catálogo y atributos de calidad](../../drivers.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-006: integración de pasarelas](../../adr/ADR-006-integracion-pasarelas.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
