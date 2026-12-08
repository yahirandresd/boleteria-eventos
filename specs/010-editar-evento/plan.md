# Plan: 010 Editar evento en borrador

El plan toma como base la [especificación de CU-10](spec.md) integrada en `main`. No rediseña la arquitectura: aterriza los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso. Reutiliza las reglas y piezas del registro (CU-01, [plan](../001-registrar-evento/plan.md)), la consulta de borradores y la sesión que define el [plan de CU-12](https://github.com/yahirandresd/boleteria-eventos/pull/307), y cubre el escenario 2 de CU-02 que quedó pendiente.

Según la vista de desarrollo, `EditarEvento` usa `RepositorioEventos` y `UnidadDeTrabajo`. Este plan le agrega `Reloj`, porque los escenarios 5, 10 y 15 comparan el inicio con la hora actual (S-14), y lo registra en la vista.

## Decisiones que aplican

| ADR | Aplicación en CU-10 |
|---|---|
| ADR-001 | `ServicioEditarEvento` implementa el puerto de entrada `EditarEvento` y solo depende de puertos de salida. Las reglas de qué se puede editar y cómo debe quedar el evento viven en `Evento` y `Localidad`, dentro de `dominio/`, igual que en el registro. |
| ADR-002, ADR-003 | La web del organizador muestra el formulario de edición con los datos actuales del borrador y presenta el resultado o el rechazo con Jinja2 y la plantilla base, sin repetir en la plantilla las reglas del núcleo. |
| ADR-004, ADR-005 | Editar bloquea la fila del evento (`SELECT ... FOR UPDATE`), como publicar y cancelar, para que una edición no se cruce con una publicación o una cancelación del mismo evento. En la misma transacción se reemplazan los datos del evento y todas sus localidades; si algo falla, la unidad de trabajo revierte y no queda ningún cambio a medias (escenario 11). La restricción `UNIQUE (identificador_evento, nombre)` de la tabla `localidades` respalda la regla de nombres sin repetir. |
| ADR-008 | `Reloj.ahora()` da la hora actual para exigir un inicio posterior (S-14), también cuando no se cambia la fecha: un borrador vencido se reprograma en la misma edición (escenarios 5 y 15). El núcleo no lee la hora del sistema. |
| ADR-009 | Editar es una pantalla de administración: exige `SesionOrganizador` de CU-12 al ver y al enviar (escenario 16). |
| ADR-010 | Los rechazos son errores del núcleo y el adaptador web los convierte en el mensaje que ve el organizador. |
| ADR-011 | CU-10 no cambia el esquema: reutiliza las tablas `eventos` y `localidades`. |

ADR-006 y ADR-007 no agregan nada: CU-10 no usa pasarelas ni adaptadores nuevos.

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los números son los escenarios de [spec.md](spec.md).

### Núcleo

| Capa | Archivos o clases | Escenarios |
|---|---|---|
| Dominio | `evento.py`: operación `editar(nombre, inicio, lugar, localidades, ahora)`. Solo acepta un evento en `borrador` y lo deja en `borrador`, con el mismo identificador. Aplica las mismas reglas de `Evento.crear` (al menos una localidad, nombres sin repetir e inicio posterior a `ahora`); esas comprobaciones se comparten entre `crear` y `editar`, sin duplicarlas. Si el evento está `publicado` y cambian sus localidades, rechaza con «Las localidades de un evento publicado no se modifican.»; en cualquier otro estado distinto de `borrador`, con «Solo se puede editar un evento en borrador.». | 1–5, 7, 9, 10, 12, 13, 15 |
| Dominio | `localidad.py`: sin cambios. `Localidad.crear` ya valida aforo y precio mínimos (S-12). Las localidades se reconocen por su nombre dentro del evento, así que renombrar es reemplazar una localidad por otra con el nombre nuevo (escenario 4). | 2–4, 8 |
| Entrada | `puertos/entrada/editar_evento.py`: puerto ABC `EditarEvento`. `solicitud_edicion_evento.py`: DTO con el identificador del evento, nombre, fecha, hora de inicio, lugar y la lista de `DatosLocalidad` (reutiliza el DTO de CU-01). `resultado_edicion_evento.py`: DTO con los mismos datos del evento después de editar y su estado. | 1–15 |
| Aplicación | `aplicacion/servicio_editar_evento.py`: `ServicioEditarEvento`. Revisa los datos obligatorios y lee fecha y hora igual que `ServicioRegistrarEvento`, con los mismos mensajes; esa lectura se comparte entre los dos servicios. Construye las localidades con `Localidad.crear`, abre la unidad de trabajo, lee el evento con `obtener_con_bloqueo`, pide la hora a `Reloj`, le pide al evento que se edite, guarda y confirma. | 1–15 |
| Errores | Las reglas de los datos usan `ErrorRegistroEvento`, con los mismos mensajes del registro (escenarios 6–10 y 15). `errores/error_edicion_evento.py`: `ErrorEdicionEvento`, para lo propio de la edición: el evento no existe, no está en borrador o es un evento publicado al que se le cambian las localidades. | 6–10, 12–15 |
| Salida | `RepositorioEventos` agrega `actualizar(evento)`, que guarda nombre, lugar e inicio y reemplaza todas las localidades del evento, en la transacción actual. | 1–5, 11 |

### Adaptadores

| Capa | Archivos o clases | Escenarios |
|---|---|---|
| Persistencia | `repositorio_eventos_postgresql.py` implementa `actualizar`: un `UPDATE` de la fila del evento, el borrado de sus localidades y la inserción de las nuevas, todo dentro de la transacción que tiene el bloqueo. Un evento en borrador no tiene reservas (CU-04 solo reserva eventos publicados), así que reemplazar las localidades no afecta ninguna reserva. | 1–5, 11 |
| Web del organizador | `adaptadores/entrada/web/edicion_evento.py`: `GET /edicion-evento?identificador_evento=...` muestra el formulario lleno con los datos actuales del borrador; `POST /edicion-evento` arma `SolicitudEdicionEvento`, llama a `EditarEvento` y presenta el resultado o el rechazo, conservando lo que escribió el organizador. Las dos rutas exigen `SesionOrganizador`: sin sesión responden con un `303` a `GET /ingreso` y no llaman al caso de uso. | 1–16 |
| Web del organizador | `plantillas/edicion_evento.html`: el mismo formulario de filas de localidades del registro, con la plantilla base. Las filas vacías no cuentan (igual que en CU-01). | 1–15 |
| Consulta del formulario | El `GET` obtiene los datos actuales con `ConsultarBorradores` (plan de CU-12). Para eso, su resultado incluye de cada borrador también la fecha, la hora, el lugar y las localidades, no solo el identificador, el nombre y el inicio. Si el identificador no aparece en la lista, el `GET` muestra «El evento no está disponible para editar» y omite el formulario. El `POST` sí consulta el evento bajo bloqueo y presenta el motivo del rechazo previsto para cada caso (escenarios 12–14). | 1, 13, 14 |
| Enlaces | La lista de borradores de la publicación de eventos (CU-12) agrega, en cada borrador, el enlace «Editar». | 1 |
| Composición | `main.py`: compone `ServicioEditarEvento` con la unidad de trabajo y `Reloj`, y monta la ruta con `SesionOrganizador`. | 1–16 |

## Flujo

No hay un diagrama de secuencia de CU-10 en `docs/vistas/escenarios/`. El flujo es este:

1. El organizador, con sesión, elige «Editar» en un borrador. `GET /edicion-evento` muestra el formulario con sus datos actuales.
2. Envía el formulario. `edicion_evento.py` arma `SolicitudEdicionEvento` y llama a `ServicioEditarEvento`.
3. El servicio revisa los datos obligatorios y el formato de fecha y hora, y construye las localidades. Si algo falla, rechaza sin abrir la transacción (escenarios 6 y 8).
4. Abre la unidad de trabajo, lee el evento con bloqueo y pide la hora a `Reloj`. Si el evento no existe, rechaza (escenario 14).
5. `Evento.editar` comprueba el estado y las reglas del registro. Si rechaza, la unidad de trabajo revierte y nada cambia (escenarios 7, 9, 10, 11, 12, 13 y 15).
6. Si todo es válido, `RepositorioEventos.actualizar` guarda el evento y sus localidades y la unidad de trabajo confirma. El organizador ve el evento editado, que sigue en `borrador` y no aparece en la cartelera.

## Datos

- `Evento`: identificador (no cambia), nombre, inicio, lugar y estado, que sigue en `borrador`.
- `Localidad`: nombre, aforo y precio. Se reemplazan todas en cada edición.
- Tablas `eventos` y `localidades`, sin cambios en el esquema.

## Validación prevista

- Con el reloj controlable en 2026-12-10 10:00 y un borrador propio por escenario, porque una edición aceptada cambia los datos del siguiente.
- En PostgreSQL se registra, antes y después de cada envío, la fila del evento y sus localidades. En los rechazos se comprueba que no cambió nada, también en el escenario 11, donde el nombre válido y la localidad inválida van en la misma edición.
- Escenarios 5 y 15: se adelanta el reloj a 2026-12-21 09:00 con un borrador cuyo inicio ya pasó.
- Escenarios 12 y 13: se usan los eventos publicado y cancelado de los datos de demostración, y se comprueba que siguen igual.
- Con sesión, abrir el formulario con identificadores de un evento publicado, uno cancelado y uno inexistente. En los tres casos se debe ver el mismo mensaje de indisponibilidad, sin formulario. Enviar por `POST` una edición del lugar con esos identificadores y comprobar el motivo de los escenarios 13 y 14.
- Escenario 16: el `GET` y el `POST` se prueban sin cookie y con una cookie alterada; el borrador no cambia.

## Fuera de alcance

- Eliminar un borrador: un borrador que no sirve se cancela con CU-09.
- Editar un evento publicado o cancelado.
- Cambiar el estado del evento: publicarlo es CU-02 y cancelarlo es CU-09.

## Decisiones tomadas en este plan

- **`EditarEvento` usa `Reloj`.** La vista de desarrollo solo le asignaba `RepositorioEventos` y `UnidadDeTrabajo`, pero la especificación exige comparar el inicio con la hora actual (S-14). Se agrega `Reloj` en la vista, igual que en `RegistrarEvento`.
- **El formulario de edición se llena con `ConsultarBorradores`.** En lugar de crear otra consulta, el resultado de la consulta de borradores de CU-12 incluye los datos completos de cada borrador.

No quedan decisiones pendientes.
