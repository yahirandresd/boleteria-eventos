# ESC-04 · Emitir y entregar boletas

Secuencia basada en la [especificación de CU-07](../../../specs/007-emitir-entregar-boletas/spec.md). La secuencia recoge el guardado de las boletas y de la notificación pendiente en una misma transacción, según el ADR-010.

```mermaid
sequenceDiagram
    participant P as ProcesarResultadoPago (CU-06)
    participant E as EntregarBoletas
    participant C as GeneradorCodigos
    participant Q as GeneradorQr
    participant U as UnidadDeTrabajo y repositorios
    participant M as ServicioMensajeria
    participant T as Adaptador periódico

    P->>E: Emitir boletas tras una aprobación viable
    E->>U: Abrir unidad de trabajo
    loop Por cada boleta mientras se pueda completar el juego
        loop Hasta tres intentos por boleta, mientras no haya un código único
            E->>C: Generar código con al menos 128 bits aleatorios
            C-->>E: Código
            E->>U: Comprobar unicidad del código
        end
        opt Código único obtenido
            E->>Q: Generar QR de la boleta
            Q-->>E: QR
        end
    end
    alt Se agotan los tres intentos de alguna boleta
        E->>U: Revertir la emisión sin guardar boletas ni aviso de entrega
        E->>U: Conservar la emisión pendiente y la compra pagada
    else Juego completo
        E->>U: Guardar boletas y notificación pendiente
        E->>U: Confirmar emisión
        E->>M: Enviar las boletas al comprador
        alt Envío exitoso
            E->>U: Registrar envío e intento
        else Falla de mensajería
            Note over U: Se conservan la compra, las boletas y la notificación pendiente
            E->>U: Registrar intento fallido
            loop En cada ciclo, si está pendiente y la reserva sigue pagada
                T->>M: Reintentar el envío de las mismas boletas
                T->>U: Registrar intento y resultado
            end
            opt Se agotan cinco intentos sin éxito
                T->>U: Dejar la notificación para atención manual
            end
        end
    end
    opt Hay una emisión pendiente en un ciclo posterior
        T->>U: Consultar estado de la reserva
        alt La reserva sigue pagada
            T->>E: Reintentar la emisión del juego completo
        else La reserva fue anulada
            T->>U: Descartar la emisión pendiente sin guardar boletas ni avisos
        end
    end
```

Una confirmación repetida no vuelve a emitir boletas ni crea otro aviso. Si el envío falla, el comprador puede consultar sus boletas en CU-11. Si CU-09 anula la reserva antes del reintento, se descarta la entrega pendiente. La generación tiene hasta tres intentos por boleta en cada emisión (escenarios 13 y 14). El límite de cinco intentos corresponde a la entrega de avisos (DT-05).

- [Catálogo y atributos de calidad](../../drivers.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
