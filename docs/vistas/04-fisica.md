# Vista física

## Despliegue de demostración

El navegador del comprador o del organizador se comunica por HTTP con Uvicorn. En el equipo de demostración, Uvicorn ejecuta FastAPI en un solo proceso Python. Ese proceso renderiza las pantallas con Jinja2, ejecuta los casos de uso y aloja los ciclos periódicos de vencimiento, recuperación de emisiones, envío de avisos y reintento de reembolsos.

PostgreSQL 18 se ejecuta en un proceso separado. El montaje propuesto en el ADR-011 usa Docker Compose para PostgreSQL y ejecuta Python directamente en el equipo. El ADR también permite apuntar `DATABASE_URL` a una instalación existente de PostgreSQL. Esta segunda opción se utilizó para cargar el esquema y los datos ficticios de la demostración local.

```mermaid
flowchart LR
    C["Navegador del comprador"]
    O["Navegador del organizador"]
    subgraph E["Equipo de demostración"]
        A["Proceso Python: Uvicorn, FastAPI, Jinja2 y ciclos periódicos"]
        D["PostgreSQL 18: contenedor en el montaje propuesto"]
    end
    C -->|HTTP| A
    O -->|HTTP| A
    A -->|SQL vía SQLAlchemy Core y psycopg| D
```

## Responsabilidades por nodo

| Nodo | Qué ejecuta o conserva |
|---|---|
| Navegador | Envía peticiones HTTP y presenta el HTML devuelto por la aplicación. |
| Proceso Python | Ejecuta el adaptador web, los casos de uso, los repositorios y los ciclos periódicos. Aloja el reloj controlable, el SIA simulado, las pasarelas de demostración y el adaptador de mensajería seleccionado. |
| PostgreSQL | Conserva eventos, reservas, pagos, boletas, solicitudes de emisión y avisos. También guarda la pasarela asociada a cada referencia y el estado de los reembolsos que el proceso web puede recuperar tras un reinicio. El esquema y los datos de ejemplo se cargan con los scripts versionados del proyecto. |

La demostración usa pasarelas simuladas y mensajería de consola o archivo según la configuración. Los ciclos periódicos se inician con FastAPI en el mismo proceso que atiende HTTP. [Vista de procesos](02-procesos.md) · [Composición y ciclo de vida](../../src/main.py)

## Referencias

- [ADR-001: estilo arquitectónico](../adr/ADR-001-estilo-arquitectonico.md)
- [ADR-002: FastAPI](../adr/ADR-002-backend-fastapi.md)
- [ADR-003: Jinja2](../adr/ADR-003-frontend-jinja2.md)
- [ADR-004: PostgreSQL](../adr/ADR-004-base-de-datos-postgresql.md)
- [ADR-011: entorno y datos](../adr/ADR-011-entorno-y-datos.md)
