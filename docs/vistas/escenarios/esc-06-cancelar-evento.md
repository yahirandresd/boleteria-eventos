# ESC-06 · Cancelar evento

Secuencia basada en la [especificación de CU-09](../../../specs/009-cancelar-evento/spec.md). El organizador debe tener sesión y confirmar la cancelación.

```mermaid
sequenceDiagram
    actor O as Organizador
    participant W as Adaptador web
    participant C as CancelarEvento
    participant U as UnidadDeTrabajo y repositorios
    participant D as PostgreSQL
    participant A as Puerto PasarelaPago
    participant P as Pasarela original
    participant N as EnviarAvisos
    participant M as ServicioMensajeria
    participant T as Adaptador periódico

    O->>W: Solicitar y confirmar la cancelación
    alt Sin sesión o sin confirmación
        W-->>O: Solicitar ingreso o mantener el evento
    else Con sesión y confirmación
        W->>C: Ejecutar CancelarEvento
        C->>U: Abrir unidad de trabajo y cargar el evento
        U->>D: Bloquear fila del evento (SELECT FOR UPDATE)
        C->>C: Comprobar estado y hora de inicio con Reloj
        alt Evento inexistente, cancelado o ya iniciado
            C->>U: Cerrar sin cambios
            C-->>W: Informar el rechazo
        else Evento cancelable
            C->>U: Guardar evento cancelado y anular reservas vigentes o pagadas
            C->>U: Anular sus boletas emitidas y descartar entregas pendientes
            C->>U: Marcar pagos aprobados para reembolso y guardar avisos pendientes
            U->>D: Confirmar todos los cambios y liberar el bloqueo
            loop Por cada pago marcado para devolución
                C->>A: Solicitar reembolso por referencia original
                A->>P: Reembolsar por la pasarela del cobro
                alt Reembolso confirmado
                    P-->>A: Confirmación
                    A-->>C: Reembolso confirmado
                    C->>U: Guardar reembolsado en una transacción corta
                else Reembolso fallido
                    Note over C,U: Conservar reembolso pendiente para reintento periódico
                end
            end
            loop Por cada reserva pagada, después de intentar su reembolso
                C->>N: enviar_de_reserva(identificador_reserva)
                N->>U: Tomar aviso pendiente y leer el estado actual del pago
                N->>M: Enviar aviso de cancelación con el estado del reembolso
                alt Envío exitoso
                    N->>U: Registrar aviso enviado e intento
                else Falla de mensajería
                    N->>U: Conservar aviso pendiente con un intento
                end
            end
            C-->>W: Devolver evento cancelado y conteo de reembolsos
        end
        W-->>O: Mostrar resultado
    end
    opt Queda un aviso pendiente
        T->>N: procesar_pendientes()
        N->>U: Tomar el mismo aviso y releer el estado del pago
        N->>M: Reintentar el envío
        N->>U: Registrar resultado y pasar a atención manual al quinto fallo
    end
```

Si el evento no tiene ventas, la cancelación termina sin avisos ni devoluciones. Las reservas vencidas conservan su estado. Un pago pendiente al cancelar sigue pendiente y CU-09 no avisa al comprador de esa reserva. Si la pasarela confirma más tarde un cobro de ese evento, CU-06 solicita el reembolso y avisa una sola vez (S-07).

El bloqueo se comparte con CU-04 y CU-06. Si una aprobación y una cancelación coinciden, se solicita un solo reembolso y no quedan boletas válidas. Una devolución fallida no revierte la cancelación. Si el aviso ya informó que el reembolso está en trámite, confirmarlo después no genera otro aviso.

- [Catálogo de casos de uso](../../drivers.md)
- [Regla S-07](../../vision.md)
- [Vista de desarrollo](../03-desarrollo.md)
- [ADR-005: persistencia](../../adr/ADR-005-persistencia.md)
- [ADR-006: integración de pasarelas](../../adr/ADR-006-integracion-pasarelas.md)
- [ADR-010: errores y notificaciones](../../adr/ADR-010-errores-y-notificaciones.md)
