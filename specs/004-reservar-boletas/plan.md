# Plan: 004 Reservar boletas

El plan toma como base la [especificación de CU-04](spec.md) integrada en `main`.

## Decisiones que aplican

| ADR | Aplicación en CU-04 |
|---|---|
| ADR-001 | El servicio implementa el puerto de entrada en el núcleo y depende de puertos de salida. |
| ADR-002, ADR-003 | La web del comprador recibe el formulario con FastAPI y presenta el resultado con Jinja2. |
| ADR-004, ADR-005 | PostgreSQL y SQLAlchemy Core quedan en el adaptador de persistencia. Se bloquea primero la fila del evento y se guarda dentro de la misma unidad de trabajo. La consulta al SIA queda fuera de la transacción. |
| ADR-007 | Se carga `ConsultaSia` por configuración y se usa `GeneradorCodigos` para el identificador aleatorio. |
| ADR-008 | `Reloj` determina la hora de creación, el vencimiento, el cierre de venta y qué reservas siguen vigentes. |
| ADR-009, ADR-010 | El comprador entrega documento, correo y celular. Los adaptadores traducen las fallas a errores del núcleo y la web presenta el mensaje correspondiente. |
| ADR-011 | El esquema SQL y los datos de demostración respaldan la validación manual. |

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md).

| Capa | Archivos o clases que intervienen | Escenarios |
|---|---|---|
| Entrada del núcleo | `src/hexagono/puertos/entrada/reservar_boletas.py`: puerto ABC `ReservarBoletas`. DTO de solicitud y resultado en archivos separados, como dataclasses de tipos simples. | 1–19 |
| Aplicación y dominio | `src/hexagono/aplicacion/`: servicio de CU-04. `src/hexagono/dominio/`: `Evento`, `Localidad`, `Comprador`, `Reserva` y `Tarifa`. `src/hexagono/errores/`: errores del caso de uso. El servicio también rechaza el documento, el correo o el celular con formato no válido. | 1–19 |
| Puertos de salida | En `src/hexagono/puertos/salida/`: `RepositorioEventos`, `RepositorioReservas`, `UnidadDeTrabajo`, `ConsultaSia`, `GeneradorCodigos` y `Reloj`. Los repositorios permiten leer el evento bloqueado y las reservas relevantes y guardar la nueva reserva. | 1–15, 17–18 |
| Persistencia | En `src/adaptadores/salida/persistencia/`: repositorios PostgreSQL de eventos y reservas y `UnidadDeTrabajoPostgresql`. En `datos/`: esquema y datos de demostración según ADR-011. | 1, 4–5, 7–14, 17–18 |
| Adaptadores externos | `SiaSimulado` para clasificación del público y falla del SIA, `RelojSistema` o `RelojControlable`, y `GeneradorCodigosSeguro`. | 1–5, 12–13, 15 |
| Web y composición | En `src/adaptadores/entrada/web/`: formulario y resultado en la web del comprador, y uso de la pantalla de demostración para adelantar el reloj controlable. `src/configuracion/` carga los adaptadores y `src/main.py` conecta el servicio con ellos. La plantilla repite las reglas de formato como ayuda del navegador. | 1, 6, 10, 12–16, 18, 19 |

## Flujo

La arquitectura deja pendientes los diagramas de secuencia. Este flujo sigue los escenarios de la especificación.

1. Recibir el evento, la localidad, la cantidad, el documento, el correo y el celular. Validar la cantidad de 1 a 4 y la presencia de los datos del comprador.
2. Consultar al SIA fuera de la transacción. Si no responde en cinco segundos, indicar que se intente de nuevo y terminar sin crear la reserva.
3. Abrir la unidad de trabajo, bloquear la fila del evento y obtener la hora del puerto `Reloj`. Comprobar que el evento está publicado, que aún no inicia y que la localidad pertenece al evento.
4. Calcular el cupo de la localidad y el total de boletas del documento en todo el evento contando las pagadas y las reservas vigentes. Rechazar si falta cupo o si la solicitud supera cuatro boletas para ese documento. Una reserva deja de contar al alcanzar su vencimiento, aunque su estado persistido siga como vigente.
5. Comprobar si el documento ya tiene aplicado el descuento del evento en una compra pagada o una reserva vigente. Si corresponde, aplicar 50 % para estudiante o 30 % para egresado a una sola boleta. Si cumple ambas condiciones, aplicar el 50 %. Redondear el precio de esa boleta al peso más cercano, con medio peso hacia arriba.
6. Generar el identificador por puerto, guardar la reserva con vencimiento a los diez minutos y confirmar la transacción. Devolver los datos de la reserva mediante el DTO de salida. Los rechazos dejan el cupo intacto.

## Datos

- `Evento` y `Localidad`: estado, inicio, aforo y precio en pesos enteros.
- `Comprador`: documento como referencia para el límite y el descuento. Cada reserva conserva el correo y el celular recibidos en su propia solicitud.
- `Reserva`: identificador, evento, localidad, comprador, contacto, cantidad, creación, vencimiento, estado, valor y descuento aplicado, según corresponda. Las reservas pagadas y vigentes alimentan el cálculo de cupo, límite y descuento.

## Fuera de alcance

Publicación y consulta de cartelera (CU-02 y CU-03), pago y procesamiento de resultados (CU-05 y CU-06), emisión y entrega de boletas (CU-07), actualización periódica del estado de reservas vencidas (CU-08) y consulta posterior de la reserva (CU-11). CU-04 calcula la vigencia al reservar.
