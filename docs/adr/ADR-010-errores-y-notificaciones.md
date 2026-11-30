# ADR-010: Tratar los errores por puerto y reintentar notificaciones

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

Una falla de mensajería no puede perder boletas (EAC-07, S-09). Las fallas del SIA, la pasarela y la mensajería deben tratarse igual sin importar el proveedor (PA-07).

## Alternativas consideradas

- **A) Enviar dentro de la transacción de compra.** Una falla del mensaje deshace la compra.
- **B) Enviar después y descartar si falla.** Simple, pero el comprador puede no recibir sus boletas.
- **C) Guardar la notificación con la compra y enviarla después, con reintento.** No pierde mensajes; agrega una tabla.

## Decisión

Se elige la opción C. La notificación se guarda como pendiente en la misma transacción que emite las boletas. Después se envía y, si falla, el adaptador periódico reintenta. Los reembolsos que fallan quedan como `reembolso_pendiente` y también se reintentan.

Cada adaptador traduce las fallas de su proveedor a errores definidos en el núcleo. El adaptador web los convierte en un mensaje para la persona.

## Consecuencias

### Positivas

- La compra no depende de que la mensajería esté disponible.

### Negativas y costos aceptados

- Una notificación se puede enviar dos veces si el proceso cae después del envío.

### Riesgos asumidos

- Reintentos sin fin. Mitigación: máximo de intentos registrado (DT-05).

### Vistas que modifica

[Lógica](../vistas/01-logica.md) y [Desarrollo](../vistas/03-desarrollo.md).
