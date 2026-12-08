# Vista de desarrollo: hexágono, puertos y adaptadores

> **Estado: borrador para revisión del equipo.** Muestra el estilo aceptado en [ADR-001](../adr/ADR-001-estilo-arquitectonico.md). Para programadores.

## 1. Presentación principal

```text
src/
├── hexagono/                     ← núcleo
│   ├── dominio/                  ← entidades y reglas de negocio
│   ├── aplicacion/               ← servicios: un caso de uso por clase
│   ├── puertos/
│   │   ├── entrada/              ← lo que el núcleo ofrece, con sus DTO
│   │   └── salida/               ← lo que el núcleo necesita
│   └── errores/                  ← errores del núcleo
├── adaptadores/
│   ├── entrada/
│   │   ├── web/                  ← FastAPI y plantillas Jinja2
│   │   └── periodico/            ← vencimientos y reintentos
│   └── salida/
│       ├── persistencia/         ← PostgreSQL
│       ├── pagos/
│       ├── mensajeria/
│       ├── sia/
│       ├── reloj/
│       ├── codigos/
│       ├── qr/
│       └── claves/
├── configuracion/                ← lee el entorno y carga adaptadores
├── datos/                        ← esquema SQL y datos de demostración
└── main.py                       ← composición
```

![Diagrama de componentes y dependencias](../diagramas/03-desarrollo.svg)

[Fuente PlantUML](../diagramas/03-desarrollo.puml)

### Regla de dependencia

| Carpeta | Puede importar |
|---------|----------------|
| `hexagono/dominio/` | Solo la biblioteca estándar y `hexagono/errores/` |
| `hexagono/puertos/` | `hexagono/dominio/` |
| `hexagono/aplicacion/` | `hexagono/dominio/`, `hexagono/puertos/` y `hexagono/errores/` |
| `adaptadores/` | `hexagono/` y sus bibliotecas; un adaptador no importa a otro de distinto puerto |
| `configuracion/` | `hexagono/puertos/`; carga los adaptadores por su ruta |
| `main.py` | Todo: es el único que conoce el conjunto |

En el núcleo tampoco se lee la hora del sistema, ni se generan códigos aleatorios: se usan los puertos `Reloj` y `GeneradorCodigos`.

Los puertos son clases abstractas (`ABC`). Los DTO son `dataclass` con tipos simples.

## 2. Catálogo de elementos

### Puertos de entrada y casos de uso

| Puerto de entrada | Caso de uso | Puertos de salida que usa |
|-------------------|-------------|---------------------------|
| `RegistrarEvento` | CU-01 | `RepositorioEventos`, `UnidadDeTrabajo`, `GeneradorCodigos`, `Reloj` |
| `PublicarEvento` | CU-02 | `RepositorioEventos`, `UnidadDeTrabajo`, `Reloj` |
| `ConsultarCartelera` | CU-03 | `RepositorioEventos`, `RepositorioReservas`, `Reloj` |
| `ReservarBoletas` | CU-04 | `RepositorioEventos`, `RepositorioReservas`, `ConsultaSia`, `UnidadDeTrabajo`, `GeneradorCodigos`, `Reloj` |
| `PagarReserva` | CU-05 | `RepositorioEventos`, `RepositorioReservas`, `RepositorioPagos`, `PasarelaPago`, `UnidadDeTrabajo`, `GeneradorCodigos`, `Reloj` |
| `ProcesarResultadoPago` | CU-06 | `RepositorioEventos`, `RepositorioReservas`, `RepositorioPagos`, `RepositorioNotificaciones`, `RepositorioSolicitudesEmision`, `PasarelaPago`, `UnidadDeTrabajo`, `Reloj` |
| `EntregarBoletas` | CU-07 | `RepositorioEventos`, `RepositorioReservas`, `RepositorioBoletas`, `RepositorioNotificaciones`, `RepositorioSolicitudesEmision`, `GeneradorCodigos`, `GeneradorQr`, `UnidadDeTrabajo` |
| `EnviarAvisos` | CU-06, CU-07, CU-09 | `RepositorioReservas`, `RepositorioBoletas`, `RepositorioPagos`, `RepositorioNotificaciones`, `ServicioMensajeria`, `UnidadDeTrabajo` |
| `VencerReservas` | CU-08 | `RepositorioReservas`, `UnidadDeTrabajo`, `Reloj` |
| `CancelarEvento` | CU-09 | `RepositorioEventos`, `RepositorioReservas`, `RepositorioPagos`, `RepositorioBoletas`, `RepositorioNotificaciones`, `PasarelaPago`, `UnidadDeTrabajo`, `Reloj` |
| `EditarEvento` | CU-10 | `RepositorioEventos`, `UnidadDeTrabajo`, `Reloj` |
| `ConsultarReserva` | CU-11 | `RepositorioReservas`, `RepositorioPagos`, `RepositorioBoletas`, `Reloj` |
| `IngresarOrganizador` | CU-12 | `RepositorioOrganizadores`, `VerificadorClave` |
| `ConsultarBorradores` | CU-02, CU-10, CU-12 | `RepositorioEventos`, `UnidadDeTrabajo` |

Para aplicar una respuesta inmediata de la pasarela, `PagarReserva` invoca `ProcesarResultadoPago` (puerto de entrada), como establece [ADR-006](../adr/ADR-006-integracion-pasarelas.md). El adaptador web de confirmaciones usa ese mismo puerto para los resultados posteriores.

Al aprobar una compra viable, CU-06 registra la solicitud pendiente en la misma `UnidadDeTrabajo` que guarda el pago aprobado y la reserva pagada. `RepositorioSolicitudesEmision.registrar_pendiente(identificador_reserva, referencia_pago)` conserva una sola solicitud por reserva en PostgreSQL. CU-07 recupera las pendientes después de reiniciar, vuelve a leer la reserva bajo el bloqueo del evento y confirma las boletas, el aviso y la finalización de la solicitud en una sola transacción. Si la reserva está anulada, descarta la solicitud.

### Puertos de salida y adaptadores

| Puerto de salida | Adaptadores | ADR |
|------------------|-------------|-----|
| `RepositorioEventos`, `RepositorioReservas`, `RepositorioPagos`, `RepositorioBoletas`, `RepositorioNotificaciones`, `RepositorioSolicitudesEmision`, `RepositorioOrganizadores` | Un repositorio PostgreSQL por puerto | ADR-004, ADR-005 |
| `UnidadDeTrabajo` | `UnidadDeTrabajoPostgresql` | ADR-005 |
| `PasarelaPago` | `PasarelaInmediata`, `PasarelaDiferida`, `EnrutadorPasarelas` | ADR-006 |
| `ServicioMensajeria` | `MensajeriaConsola`, `MensajeriaArchivo` | ADR-007, ADR-010 |
| `ConsultaSia` | `SiaSimulado` | ADR-007 |
| `Reloj` | `RelojSistema`, `RelojControlable` | ADR-008 |
| `GeneradorCodigos` | `GeneradorCodigosSeguro` | ADR-007 |
| `GeneradorQr` | `GeneradorQrImagen` | ADR-007 |
| `VerificadorClave` | `VerificadorClaveScrypt` | ADR-009 |

### Adaptadores de entrada y composición

| Componente | Responsabilidad | ADR |
|------------|-----------------|-----|
| Web del organizador | Pantallas de administración, con sesión | ADR-002, ADR-003, ADR-009 |
| Web del comprador | Cartelera, reserva, pago y estado | ADR-002, ADR-003 |
| Web de confirmaciones | Recibe resultados de la pasarela | ADR-006 |
| Web de demostración | Se habilita con `RelojControlable`. `main.py` inyecta la misma instancia que usan los casos de uso | ADR-008 |
| Tarea periódica | Vence reservas, retoma emisiones pendientes y reintenta envíos y reembolsos | ADR-008, ADR-010 |
| `configuracion/` | Lee el entorno, carga y valida adaptadores | ADR-007 |
| `datos/` | Esquema SQL y script de datos de demostración | ADR-011 |
| `main.py` | Conecta servicios, puertos y adaptadores | ADR-001 |

## 3. Justificación

- RT-01 y ADR-001: un solo límite y dependencias hacia el núcleo.
- EAC-01, EAC-02 y RT-04: pasarela y mensajería son adaptadores elegidos por configuración.
- EAC-03 y ADR-005: el bloqueo está en la persistencia y lo dirige `UnidadDeTrabajo`.
- RT-03, EAC-05 y ADR-008: la hora solo llega por `Reloj`.
- RT-05: las dos partes web invocan los puertos de entrada de sus casos de uso en el mismo núcleo.

## 4. Comportamiento

Los diagramas de secuencia disponibles y el estado de los demás figuran en el [inventario de escenarios (+1)](../drivers.md#6-escenarios-1).

## 5. Vistas relacionadas

- [Lógica](01-logica.md) describe las entidades de `dominio/`.
- [Procesos](02-procesos.md) explica la concurrencia, las transacciones y la tarea periódica.
- [Física](04-fisica.md) muestra el despliegue de demostración.

## Comprobación

Desde `src/`, estas búsquedas no deben devolver nada:

```powershell
git grep -nE "adaptadores|configuracion|fastapi|sqlalchemy|jinja2|psycopg|qrcode" -- hexagono
```

```powershell
git grep -nE "datetime\.now|date\.today|time\.time|secrets|random|uuid" -- hexagono
```
