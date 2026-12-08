# ESC-01 · Reservar boletas

[CU-04](../../../specs/004-reservar-boletas/spec.md) · [EAC-03](../../drivers.md#6-escenarios-1)

El comprador envía el formulario de reserva. El servicio consulta el SIA antes de abrir la transacción y confirma la reserva antes de devolver su identificador.

```mermaid
sequenceDiagram
    actor C as Comprador
    participant W as Adaptador web
    participant S as ServicioReservarBoletas
    participant I as ConsultaSia
    participant U as UnidadDeTrabajo
    participant E as RepositorioEventos
    participant R as RepositorioReservas
    participant H as Reloj
    participant G as GeneradorCodigos
    participant P as PostgreSQL

    C->>W: POST /reserva con evento, localidad, cantidad y contacto
    W->>S: ejecutar(SolicitudReserva)
    S->>S: Validar cantidad y datos de contacto
    S->>I: clasificar(documento)
    I-->>S: Tipo de público
    S->>U: Entrar a la unidad de trabajo
    U->>P: Abrir transacción
    S->>E: obtener_con_bloqueo(identificador_evento)
    E->>P: SELECT del evento FOR UPDATE
    E->>P: Leer localidades
    E-->>S: Evento con localidades
    S->>H: ahora()
    H-->>S: Hora actual
    S->>S: Verificar venta y localidad
    S->>R: listar_por_evento(identificador_evento)
    R->>P: Consultar reservas del evento
    P-->>R: Filas de reservas
    R-->>S: Reservas del evento
    S->>S: Calcular cupo, límite por documento y valor
    S->>G: generar()
    G-->>S: Identificador de reserva
    S->>S: Crear reserva vigente durante diez minutos
    S->>R: agregar(reserva)
    R->>P: INSERT de la reserva
    S->>U: confirmar()
    U->>P: COMMIT y liberación del bloqueo
    S-->>W: ResultadoReserva
    W-->>C: HTTP 200 y confirmación en HTML
```

## Rechazos y última boleta

- Cantidad inválida, datos requeridos ausentes o consulta fallida al SIA devuelven HTTP 400 antes de abrir la transacción.
- Evento fuera de venta, localidad inválida, cupo insuficiente o límite de cuatro boletas superado devuelven HTTP 400. La unidad de trabajo revierte la transacción y libera el bloqueo.
- Si dos solicitudes compiten por la última boleta, la segunda espera por la fila del evento. Después de que la primera confirma, la segunda consulta las reservas y calcula el cupo con esa reserva incluida. Si el cupo quedó en cero, rechaza la solicitud.

## Implementación

- [Adaptador web de reserva](../../../src/adaptadores/entrada/web/reserva.py)
- [Servicio de reserva](../../../src/hexagono/aplicacion/servicio_reservar_boletas.py)
- [ADR-005: persistencia y bloqueo](../../adr/ADR-005-persistencia.md)
