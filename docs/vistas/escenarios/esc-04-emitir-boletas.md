# ESC-04 · Emitir y entregar boletas

Borrador de arquitectura para CU-07. La secuencia recoge el guardado de las boletas y de la notificación pendiente en una misma transacción, según el ADR-010.

```mermaid
sequenceDiagram
    participant E as EntregarBoletas
    participant C as GeneradorCodigos
    participant Q as GeneradorQr
    participant U as UnidadDeTrabajo y repositorios
    participant M as ServicioMensajeria
    participant T as Adaptador periódico

    Note over E: Compra pagada
    E->>U: Abrir unidad de trabajo
    loop Por cada boleta de la compra
        E->>C: Generar código
        C-->>E: Código
        E->>Q: Generar QR de la boleta
        Q-->>E: QR
    end
    E->>U: Guardar boletas y notificación pendiente
    E->>U: Confirmar emisión
    E->>M: Enviar las boletas al comprador
    alt Envío exitoso
        Note over E,M: El comprador recibe las boletas
    else Falla de mensajería
        Note over U: Se conservan la compra, las boletas y la notificación pendiente
        T->>M: Reintentar la entrega
    end
```

CU-07 debe precisar cómo inicia la emisión, cómo se resuelve un código repetido y cómo se registra el resultado de cada intento de entrega. El orden de generación de códigos y QR en el dibujo es ilustrativo.

- [Catálogo y atributos de calidad](../../drivers.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
