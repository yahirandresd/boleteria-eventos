# Plan: 003 Consultar cartelera

El plan cubre los siete escenarios del [spec.md](spec.md) y usa los componentes de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md).

## Decisiones que aplican

| ADR | Aplicación en CU-03 |
|---|---|
| ADR-001 | La web del comprador invoca el puerto de entrada `ConsultarCartelera`. El caso de uso depende de los puertos de salida y del dominio. |
| ADR-002, ADR-003 | FastAPI recibe las consultas de listado y detalle. Las plantillas Jinja2 presentan los datos devueltos por el caso de uso. |
| ADR-004, ADR-005 | Los adaptadores PostgreSQL de `RepositorioEventos` y `RepositorioReservas` leen y traducen los datos mediante SQLAlchemy Core. Las consultas se hacen sin el bloqueo de escritura del evento. |
| ADR-007, ADR-008 | La configuración selecciona `RelojSistema` o `RelojControlable`. La hora de Colombia que entrega `Reloj` se usa para calcular la vigencia y determinar el cierre de venta. |
| ADR-011 | El esquema SQL y los datos de demostración compartidos permiten consultar eventos y localidades desde la misma base de datos que usa la reserva. |

## Componentes

| Capa | Archivos o componentes que intervienen | Escenarios |
|---|---|---|
| Puerto de entrada y aplicación | En `src/hexagono/puertos/entrada/`, `ConsultarCartelera` y sus DTO de entrada y salida. En `src/hexagono/aplicacion/`, el servicio de consulta de listado y detalle. | 1–7 |
| Dominio | En `src/hexagono/dominio/`, se reutilizan `Evento`, `EstadoEvento`, `Localidad`, `Reserva` y `EstadoReserva`, así como las reglas comunes de cupo, vigencia y cierre de venta que usa CU-04. | 1–4, 6–7 |
| Puertos de salida | En `src/hexagono/puertos/salida/`, `RepositorioEventos` obtiene los eventos del listado o el evento con sus localidades para el detalle. `RepositorioReservas` lee las reservas del evento necesarias para calcular el cupo. `Reloj` entrega la hora de consulta. | 1–7 |
| Persistencia | En `src/adaptadores/salida/persistencia/`, los repositorios PostgreSQL existentes para eventos y reservas incorporan las lecturas de cartelera. Se usa el esquema compartido de `src/datos/`. | 1–7 |
| Entrada web | En `src/adaptadores/entrada/web/`, la web del comprador presenta cartelera y detalle, cupo agotado, lista vacía, evento no disponible y venta cerrada. Para la demostración se reutiliza la pantalla que adelanta el reloj controlable. | 1–7 |
| Reloj y composición | En `src/adaptadores/salida/reloj/` se reutilizan `RelojSistema` y `RelojControlable`. `src/configuracion/` carga el adaptador elegido y `src/main.py` lo conecta al caso de uso. En demostración, la pantalla de avance usa la misma instancia del reloj controlable. | 4, 7 |

## Flujo

El inventario de secuencias de [drivers.md](../../docs/drivers.md#6-escenarios-1) no asigna un diagrama a CU-03.

1. **Listado.** La web solicita la cartelera a `ConsultarCartelera`. El servicio obtiene los eventos publicados y devuelve nombre, fecha, hora de inicio y lugar. Si la lista está vacía, la web indica que no hay eventos disponibles. Desde la hora de inicio el evento publicado sigue visible con venta cerrada y sin opción de reservar.
2. **Detalle.** El servicio consulta el evento solicitado. Para un evento sin disponibilidad en cartelera por su estado borrador o cancelado, la web muestra que el evento no está disponible y omite sus localidades.
3. **Cupo.** Para el evento publicado, el servicio obtiene las reservas relevantes y la hora mediante `Reloj`. El dominio calcula el cupo por localidad restando al aforo las cantidades pagadas y las cantidades en reservas vigentes. Una reserva vigente deja de contarse cuando la hora alcanza su vencimiento, incluso si su estado persistido aún figura como vigente. La web muestra el precio en pesos enteros y el cupo, incluido el cero de una localidad agotada.
4. **Demostración del vencimiento.** Con `RelojControlable` seleccionado por configuración, se adelanta la hora hasta el vencimiento y se vuelve a consultar el detalle. En el escenario 4 el cupo vuelve a 100 a las 10:10. La demostración debe durar menos de un minuto y requerir cero archivos de código modificados.

## Datos

- `Evento`: identificador, nombre, fecha y hora de inicio, lugar, estado y localidades.
- `Localidad`: nombre, aforo y precio en pesos enteros. El cupo disponible se calcula para la consulta.
- `Reserva`: evento, localidad, cantidad, estado y vencimiento. Se consultan los datos necesarios para calcular el cupo.

## Fuera de alcance

Registrar y publicar eventos (CU-01 y CU-02), crear reservas (CU-04), procesar pagos y actualizar periódicamente el estado de las reservas vencidas (CU-08).
