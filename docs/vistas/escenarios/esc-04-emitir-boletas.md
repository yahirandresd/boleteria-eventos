# ESC-04 · Emitir y entregar boletas

Secuencia basada en la [especificación de CU-07](../../../specs/007-emitir-entregar-boletas/spec.md). La secuencia recoge el guardado de las boletas y de la notificación pendiente en una misma transacción, según el ADR-010.

```mermaid
sequenceDiagram
    participant P as ProcesarResultadoPago (CU-06)
    participant E as EntregarBoletas
    participant C as GeneradorCodigos
    participant Q as GeneradorQr
    participant U as UnidadDeTrabajo y repositorios
    participant A as EnviarAvisos
    participant M as ServicioMensajeria
    participant T as Adaptador periódico

    P->>E: Emitir tras confirmar una aprobación viable
    E->>U: Bloquear el evento y releer la solicitud y la reserva
    alt Solicitud ausente o ya cerrada
        Note over E,U: Terminar sin cambios
    else Reserva anulada
        E->>U: Marcar la solicitud descartada y confirmar
    else Solicitud pendiente y reserva pagada
        loop Por cada boleta, hasta tres intentos de código único
            E->>C: Generar código con al menos 128 bits aleatorios
            E->>U: Comprobar unicidad del código
            opt Código único obtenido
                E->>Q: Generar QR de la boleta
            end
        end
        alt Se agotan los intentos de alguna boleta
            E->>U: Revertir la emisión y conservar la solicitud pendiente
        else Juego completo
            E->>U: Guardar boletas, aviso pendiente y solicitud completada
            E->>U: Confirmar emisión
            E->>A: enviar_de_reserva(identificador_reserva)
            A->>U: Tomar el aviso y leer la reserva y las boletas vigentes
            A->>M: Enviar las boletas al comprador
            alt Envío exitoso
                A->>U: Registrar aviso enviado e intento
            else Falla de mensajería
                A->>U: Conservar aviso pendiente con un intento
            end
        end
    end
    opt Hay una emisión pendiente en un ciclo posterior
        T->>E: procesar_pendientes()
        Note over T,E: Repetir la emisión bajo el bloqueo del evento
    end
    opt Hay un aviso de entrega pendiente
        T->>A: procesar_pendientes()
        A->>U: Tomar el mismo aviso y releer la reserva
        alt La reserva sigue pagada y el aviso sigue pendiente
            A->>M: Reintentar el envío de las mismas boletas
            A->>U: Registrar resultado y pasar a atención manual al quinto fallo
        else La reserva está anulada o el aviso fue descartado
            Note over A,U: Omitir la entrega
        end
    end
```

Una confirmación repetida no vuelve a emitir boletas ni crea otro aviso. Si el envío falla, el comprador puede consultar sus boletas en CU-11. Si CU-09 anula la reserva antes del reintento, se descarta la entrega pendiente. La generación tiene hasta tres intentos por boleta en cada emisión (escenarios 13 y 14). El límite de cinco intentos corresponde a la entrega de avisos (DT-05).

- [Catálogo y atributos de calidad](../../drivers.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
