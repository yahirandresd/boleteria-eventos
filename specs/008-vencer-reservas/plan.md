# Plan: 008 Vencer reservas

El plan cubre los cuatro escenarios del [spec.md](spec.md) con los componentes de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md).

## Decisiones que aplican

| ADR | Aplicación en CU-08 |
|---|---|
| ADR-001 | El adaptador periódico llama al puerto de entrada `VencerReservas`. El servicio de aplicación usa `RepositorioReservas`, `UnidadDeTrabajo` y `Reloj`. |
| ADR-004, ADR-005 | El repositorio PostgreSQL usa SQLAlchemy Core para actualizar el estado dentro de una unidad de trabajo. La actualización comprueba el estado vigente y el vencimiento en la propia operación de escritura, con la hora recibida del caso de uso. |
| ADR-007, ADR-008 | El núcleo recibe la hora de Colombia por `Reloj`. Las consultas de cupo aplican el vencimiento desde el instante límite. El adaptador periódico persiste el estado vencida y la demostración reutiliza el reloj controlable elegido por configuración. |
| ADR-011 | Se reutilizan el esquema SQL y los datos de demostración para preparar las reservas de los escenarios. |

## Componentes

| Capa | Archivos o componentes | Escenarios |
|---|---|---|
| Dominio | `Reserva` y `EstadoReserva`, en `src/hexagono/dominio/`. Se reutiliza la regla de vigencia de CU-04 y el cálculo de cupo que aplica CU-03. | 1–4 |
| Puerto de entrada y aplicación | `VencerReservas` en `src/hexagono/puertos/entrada/` y su servicio en `src/hexagono/aplicacion/`. El servicio obtiene la hora y dirige la actualización en la unidad de trabajo. | 1–3 |
| Puertos de salida | En `src/hexagono/puertos/salida/`, ampliar `RepositorioReservas` con la operación de vencimiento y reutilizar `UnidadDeTrabajo` y `Reloj`. | 1–3 |
| Persistencia | En `src/adaptadores/salida/persistencia/`, agregar la escritura condicional al repositorio de reservas PostgreSQL y reutilizar `UnidadDeTrabajoPostgresql`. | 1–3 |
| Entrada y composición | En `src/adaptadores/entrada/periodico/`, la tarea periódica invoca `VencerReservas`. `src/main.py` conecta el servicio con el repositorio, la unidad de trabajo y el reloj configurado. | 1–3 |
| Demostración | Reutilizar `RelojControlable`, la web de demostración y la consulta de cartelera de CU-03. En `src/datos/` se usan el esquema y los datos de prueba compartidos. | 1, 2, 4 |

## Flujo

El diagrama [ESC-05](../../docs/drivers.md#6-escenarios-1) está pendiente en el inventario de secuencias.

1. Al consultar el cupo, CU-03 cuenta una reserva vigente solo mientras la hora de `Reloj` sea anterior a su vencimiento. A las 10:10:00 se libera el cupo de la reserva creada a las 10:00:00, aunque el proceso periódico todavía no se haya ejecutado.
2. La tarea periódica invoca `VencerReservas`. El servicio obtiene una hora de corte de `Reloj` y pide al repositorio que marque como vencidas las reservas cuyo vencimiento sea anterior o igual a esa hora y cuyo estado siga siendo vigente.
3. El adaptador comprueba ambas condiciones al escribir y la unidad de trabajo confirma la actualización. Si una confirmación concurrente ya cambió la reserva a pagada, la escritura omite esa fila. Una ejecución posterior también omite las reservas que ya pasaron a vencida. La operación cambia exclusivamente el estado de la reserva y el pago pendiente conserva su estado.
4. Para demostrar EAC-05 se adelanta 10 minutos el reloj controlable y se consulta el cupo. El escenario espera que el cupo pase de 8 a 10 en menos de un minuto y con cero archivos de código modificados.

## Datos

- `Reserva`: identificador, evento, localidad, cantidad, estado y vencimiento. La actualización modifica exclusivamente el estado.
- `Localidad`: aforo y cupo disponible calculado por la consulta de cartelera.
- `Pago`: el estado pendiente se conserva aunque venza la reserva.

## Fuera de alcance

Creación de reservas (CU-04), inicio de pagos (CU-05), confirmaciones tardías y reembolsos (CU-06), y cierre de venta por hora de inicio.
