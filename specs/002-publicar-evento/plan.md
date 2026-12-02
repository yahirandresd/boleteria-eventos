# Plan: 002 Publicar evento

El plan toma como base la [especificación de CU-02](spec.md) integrada en `main`. No rediseña la arquitectura: aterriza los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso. Reutiliza las piezas que crea CU-04 ([plan](../004-reservar-boletas/plan.md) y [tareas](../004-reservar-boletas/tasks.md)) y se coordina con CU-01 ([plan](../001-registrar-evento/plan.md) y [tareas](../001-registrar-evento/tasks.md)) y con CU-03 ([plan](../003-consultar-cartelera/plan.md) y [tareas](../003-consultar-cartelera/tasks.md)).

Según la vista de desarrollo, `PublicarEvento` usa `RepositorioEventos`, `UnidadDeTrabajo` y `Reloj`. CU-02 no usa ningún otro puerto de salida.

## Decisiones que aplican

| ADR | Aplicación en CU-02 |
|---|---|
| ADR-001 | El servicio implementa el puerto de entrada `PublicarEvento` en el núcleo y solo depende de puertos de salida. La regla de qué estado se puede publicar vive en `Evento`, dentro de `dominio/`, no en la web. |
| ADR-002, ADR-003 | La web del organizador recibe la orden de publicar con FastAPI y muestra el resultado o el rechazo con Jinja2. La plantilla solo presenta el DTO de salida y el mensaje del error. |
| ADR-004, ADR-005 | Publicar es una de las cuatro operaciones que, según ADR-005, bloquean la fila del evento (`SELECT ... FOR UPDATE`). El servicio abre la `UnidadDeTrabajo`, lee el evento bloqueado, cambia su estado y lo guarda en la misma transacción. Así, dos publicaciones a la vez, o una publicación y una reserva del mismo evento, no se cruzan. Si algo falla, la unidad de trabajo revierte y el estado no cambia. |
| ADR-007 | `Reloj` se carga por configuración con los mismos adaptadores que CU-04: `RelojSistema` o `RelojControlable`. |
| ADR-008 | `Reloj.ahora()` da la fecha y hora actuales, en hora de Colombia, para rechazar la publicación cuando ya llegó la hora de inicio (S-14). Igual que en CU-04, el límite es exacto: a las 19:00:00 ya no se publica. El núcleo no lee la hora del sistema. |
| ADR-009 | Publicar es una pantalla de administración, que según el ADR va con sesión. La sesión llega con CU-12, en la iteración 2; mientras tanto se aplica el acuerdo de abajo. |
| ADR-010 | Los rechazos son errores del núcleo; el adaptador web los convierte en el mensaje que ve el organizador. |
| ADR-011 | CU-02 no cambia el esquema: usa la columna de estado del evento que crea T-21 de CU-04. Los datos de demostración de T-30 de CU-04 aportan el evento cancelado del escenario 4. |

ADR-006 no aplica: CU-02 no usa pasarelas.

### Acuerdo para la iteración 1: acceso a la pantalla de publicación

El equipo acordó el 2026-12-01, en el [PR 108](https://github.com/yahirandresd/boleteria-eventos/pull/108#issuecomment-7334080317), que en la iteración 1 la pantalla de publicación funciona sin sesión, porque CU-12 está planeado para la iteración 2. Es deuda técnica y amplía DT-08 en [arquitectura.md](../../docs/arquitectura.md#9-riesgos-y-deuda-técnica), que ya cubría el registro de eventos (CU-01):

- **Riesgo:** con registrar y publicar sin sesión, cualquiera podría registrar un evento y ponerlo a la venta. Ya no vale el límite que tenía DT-08 solo con el registro: que un borrador no sale a la venta sin publicarse.
- **Cómo se paga:** en la iteración 2, CU-12 pone la sesión en la web del organizador. El núcleo de CU-02 no cambia, porque el control de acceso vive en el adaptador web (ADR-009).
- **Quién la acepta:** la acordaron los tres integrantes y queda aceptada cuando el gerente de desarrollo apruebe este plan.

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los números de escenario son los de [spec.md](spec.md).

### Piezas nuevas de CU-02

| Capa | Archivos o clases | Escenarios |
|---|---|---|
| Entrada del núcleo | `src/hexagono/puertos/entrada/publicar_evento.py`: puerto ABC `PublicarEvento`. `solicitud_publicacion_evento.py`: DTO con el identificador del evento. `resultado_publicacion_evento.py`: DTO con el identificador, el nombre y el estado del evento después de publicar. Todos `dataclass` de tipos simples, una clase por archivo. | 1, 3–6 |
| Aplicación | `src/hexagono/aplicacion/servicio_publicar_evento.py`: `ServicioPublicarEvento`. Abre la unidad de trabajo, lee el evento bloqueado, pide la hora a `Reloj`, le pide al evento que se publique y guarda el cambio de estado. | 1, 3–6 |
| Errores | `src/hexagono/errores/error_publicacion_evento.py`: `ErrorPublicacionEvento`, que indica el motivo del rechazo: el evento ya está publicado, está cancelado, ya llegó su hora de inicio o no existe. También el motivo «las localidades de un evento publicado no se modifican», que usa la regla de `Evento` del escenario 2. | 2–6 |
| Web del organizador | `src/adaptadores/entrada/web/plantillas/publicacion_evento.html`: resultado de la publicación o mensaje del rechazo. `src/adaptadores/entrada/web/publicacion_evento.py`: recibe el identificador, lo traduce al DTO, llama a `PublicarEvento` y presenta el resultado o el mensaje del error. La ruta no exige sesión en la iteración 1 (DT-08). | 1, 3–6 |

### Piezas de CU-04 que se reutilizan

CU-02 no vuelve a crear ninguna de estas piezas. La columna «Cambio de CU-02» dice qué agrega, si agrega algo.

| Tarea de CU-04 | Qué hace en CU-04 | Cambio de CU-02 | Escenarios de CU-02 |
|---|---|---|---|
| T-01 `EstadoEvento` (`dominio/estado_evento.py`) | Estados del evento | Ninguno. Usa `borrador`, `publicado` y `cancelado` del ciclo de vida de la [vista lógica](../../docs/vistas/01-logica.md). | 1, 3–5 |
| T-03 `Evento` (`dominio/evento.py`) | Comprueba que el evento esté a la venta | Agrega la operación de publicar: recibe la hora actual como dato y pasa de `borrador` a `publicado` solo si la hora es anterior al inicio. Rechaza si el evento ya está publicado, si está cancelado o si ya llegó su hora de inicio. El estado se revisa antes que la hora. Agrega también la regla de que las localidades de un evento publicado no se modifican: la operación que cambia el aforo de una localidad del evento rechaza el cambio si el evento está publicado. En la iteración 1 ningún puerto de entrada la llama; la usará `EditarEvento` (CU-10). | 1–5 |
| T-14 `RepositorioEventos` (`puertos/salida/repositorio_eventos.py`) | Leer y bloquear el evento | Agrega una operación para guardar el nuevo estado de un evento que ya existe. La lectura con bloqueo debe poder indicar que el evento no existe; si T-14 no lo contempla, CU-02 lo agrega. | 1, 6 |
| T-16 `UnidadDeTrabajo` (`puertos/salida/unidad_de_trabajo.py`) | Agrupar los repositorios en una transacción | Ninguno. CU-02 la abre, lee con bloqueo, guarda y confirma; si algo falla, revierte. | 1, 3–6 |
| T-18 `Reloj` (`puertos/salida/reloj.py`) | Entregar la hora | Ninguno. | 1, 5 |
| T-22 `RepositorioEventosPostgresql` (`adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`) | Leer y bloquear el evento en PostgreSQL | Implementa la operación que guarda el estado: actualiza solo la columna de estado del evento, dentro de la transacción que tiene el bloqueo. No toca las localidades. Si hace falta, devuelve «no existe» en la lectura con bloqueo. | 1, 6 |
| T-24 `UnidadDeTrabajoPostgresql` (`adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py`) | Confirmar o revertir la transacción | Ninguno. | 1, 3–6 |
| T-27 `RelojSistema` (`adaptadores/salida/reloj/reloj_sistema.py`) | Hora de Colombia | Ninguno. | 1, 5 |
| T-28 `RelojControlable` (`adaptadores/salida/reloj/reloj_controlable.py`) y T-33 pantalla de demostración (`adaptadores/entrada/web/demostracion.py`) | Adelantar el reloj en la demostración | Ninguno. Se usan en la validación para fijar 2026-12-10 10:00 y 2026-12-20 19:00. | 5 (validación de todos) |
| T-30 Datos de demostración (`datos/cargar_demostracion.py`) | Evento y compradores ficticios | Ninguno. CU-02 usa el evento cancelado que T-30 carga para el escenario 14 de CU-04, porque cancelar eventos (CU-09) es de la iteración 2. | 4 |

Para componer la aplicación, CU-02 también toca dos piezas de CU-04 fuera de la lista anterior: usa sin cambios `src/configuracion/adaptadores.py` (T-34) y agrega en `src/main.py` (T-35) el servicio `ServicioPublicarEvento` y la ruta de la web del organizador.

### Piezas de CU-01 y CU-03 que se reutilizan

| Tarea | Pieza | Uso o cambio de CU-02 | Escenarios de CU-02 |
|---|---|---|---|
| CU-01 T-12 | `adaptadores/entrada/web/plantillas/registro_evento.html` | Agrega en el resultado del registro un botón «Publicar» que envía el identificador del evento a la ruta de publicación. Así el organizador no tiene que copiar el identificador aleatorio. | 1, 3, 5 |
| CU-01 T-14 | Registro de eventos en borrador, ya conectado | Ninguno. Se usa en la validación para crear el evento de los antecedentes en `borrador`. | 1, 5 (validación) |
| CU-03 T-13 | Cartelera conectada | Ninguno. CU-03 muestra solo eventos publicados; se usa para comprobar que el evento aparece (escenario 1) o no aparece (escenario 4). | 1, 4 |
| CU-04 T-03 y T-35 | Regla «solo publicado se reserva» y web de reserva | Ninguno. Se usa para comprobar que se pueden reservar boletas del evento publicado. | 1 |

### Dependencias por etapa

CU-02 no espera a que CU-04 esté conectado para empezar: cada etapa necesita solo las tareas de su fila.

Igual que en CU-01, lo que CU-02 agrega a T-03, T-14, T-22 y T-35 de CU-04 llega en tareas propias de CU-02, que dependen de la tarea de CU-04 que crea cada pieza y van después de ella, no dentro de ella. Lo acordó el equipo en el [PR 108](https://github.com/yahirandresd/boleteria-eventos/pull/108#issuecomment-7334080317).

| Etapa de CU-02 | Qué se puede hacer | Tareas que necesita |
|---|---|---|
| 1. Núcleo | Operación de publicar en `Evento`, operación para guardar el estado en el puerto, error, DTO, puerto de entrada y servicio. Solo dominio y puertos, sin adaptadores. | CU-04 T-01, T-03, T-14, T-16 y T-18. También CU-04 T-15, porque T-16 depende de él. |
| 2. Persistencia | Guardar el estado en PostgreSQL. Sin cambios en el esquema. | CU-04 T-21, T-22 y T-24. También CU-04 T-23, porque T-24 depende de él. |
| 3. Web y composición | Plantilla y ruta de publicación, botón en el resultado del registro y conexión en `main.py`. La plantilla y la ruta se pueden escribir desde la etapa 1; el botón espera a CU-01 T-12 y la conexión a CU-04 T-27, T-34 y T-35. | CU-01 T-12; CU-04 T-27, T-34 y T-35. |
| 4. Validación | Recorrer los escenarios en `validacion.md`. | CU-04 T-28 y T-33 (reloj controlable), CU-04 T-30 (evento cancelado), CU-01 T-14 (evento en borrador) y CU-03 T-13 (cartelera). El escenario 2 se valida cuando exista `EditarEvento` (CU-10, iteración 2), y así se anota en `validacion.md`. |

Algunos archivos los cambian también tareas de CU-01 y CU-03: `evento.py` (CU-01 T-03), `repositorio_eventos.py` (CU-01 T-04, CU-03 T-05), `repositorio_eventos_postgresql.py` (CU-01 T-11, CU-03 T-08), `registro_evento.html` (CU-01 T-12) y `main.py` (CU-01 T-14, CU-03 T-13). No dependen entre sí, salvo el botón del registro, pero conviene no tenerlas abiertas a la vez para evitar conflictos.

### Cobertura de escenarios

| Escenario | Dónde se cumple |
|---|---|
| 1. Publicar un evento en borrador | `ServicioPublicarEvento` lee el evento con bloqueo (T-14, T-22) dentro de la unidad de trabajo (T-16, T-24), pide la hora a `Reloj` (T-18, T-27) y `Evento` (T-03, cambio de CU-02) pasa a `publicado`; el nuevo estado se guarda (T-14, T-22, cambio de CU-02) y se muestra en `publicacion_evento.html`. Que aparezca en la cartelera y se pueda reservar lo garantizan el estado `publicado`, CU-03 y la regla de `Evento` de CU-04 (T-03). |
| 2. Las localidades no se modifican después de publicar | Regla de `Evento` (T-03, cambio de CU-02), según la [vista lógica](../../docs/vistas/01-logica.md) («publicado, sus localidades no cambian»): rechaza el cambio de aforo con `ErrorPublicacionEvento` y el aforo sigue en 100. En la iteración 1 ningún puerto de entrada cambia localidades; el escenario se valida cuando exista `EditarEvento` (CU-10, iteración 2), y así se anota en `validacion.md`. |
| 3. El evento ya está publicado | Regla de `Evento` (T-03, cambio de CU-02); `ErrorPublicacionEvento`. No se guarda nada y el estado sigue `publicado`. |
| 4. El evento está cancelado | Regla de `Evento` (T-03, cambio de CU-02); `ErrorPublicacionEvento`. El estado sigue `cancelado`, y CU-03 no lo muestra en la cartelera porque solo lista publicados. |
| 5. Ya llegó la hora de inicio | `Reloj.ahora()` (T-18, T-27; T-28 en la validación) y regla de `Evento` (T-03, cambio de CU-02); `ErrorPublicacionEvento`. El estado sigue `borrador`. |
| 6. El evento no existe | La lectura con bloqueo (T-14, T-22) indica que no existe; `ServicioPublicarEvento` rechaza con `ErrorPublicacionEvento` y la web muestra que el evento no existe. |

En los escenarios 3 a 6 el rechazo ocurre antes de guardar, y la unidad de trabajo revierte: el estado del evento no cambia.

## Flujo

No hay diagrama de secuencia para CU-02: los escenarios ESC-01 a ESC-06 de [drivers.md](../../docs/drivers.md#6-escenarios-1) cubren solo casos primarios. Este flujo sigue la especificación.

1. La web del organizador recibe el identificador del evento, normalmente desde el botón «Publicar» del resultado del registro, y lo traduce al DTO de solicitud. La web no aplica reglas: solo traduce.
2. El servicio abre la unidad de trabajo y lee el evento con bloqueo de su fila (ADR-005). Si no existe, rechaza (escenario 6).
3. El servicio pide la hora a `Reloj` y le pide al evento que se publique con esa hora.
4. `Evento` revisa su estado: si ya está publicado o cancelado, rechaza (escenarios 3 y 4). Si está en borrador pero la hora ya llegó a su inicio, rechaza (escenario 5). Si no, pasa a `publicado`.
5. El servicio guarda el nuevo estado y confirma; al confirmar se libera el bloqueo. Si hubo un rechazo o algo falla, la unidad de trabajo revierte.
6. El servicio devuelve el DTO de resultado y la web muestra el evento publicado. Ante un `ErrorPublicacionEvento`, la web muestra el mensaje del motivo.

## Datos

- `Evento`: identificador, nombre, inicio (en hora de Colombia) y estado. CU-02 solo cambia el estado. Lo crea T-03 de CU-04; CU-02 le agrega la operación de publicar.
- `EstadoEvento`: `borrador`, `publicado` y `cancelado`. CU-02 hace la transición `borrador` → `publicado` del ciclo de vida.
- `Localidad`: nombre, aforo y precio. CU-02 no la cambia; `Evento` impide cambiar sus localidades una vez publicado, y el escenario 2 comprueba que su aforo sigue igual.

## Fuera de alcance

- Registrar el evento (CU-01) y mostrarlo en la cartelera (CU-03).
- Cancelar un evento (CU-09) o volverlo a borrador: el ciclo de vida no tiene la transición `publicado` → `borrador`.
- Editar el evento o sus localidades mientras está en borrador (CU-10). CU-02 solo deja en `Evento` la regla que impide cambiar las localidades de un evento publicado.
- Iniciar sesión como organizador (CU-12).
- Reservar boletas (CU-04).
- Una pantalla con la lista de eventos del organizador: no está en la spec; se publica desde el resultado del registro.

## Decisiones pendientes

Ninguna. Las tres que dejó la primera versión de este plan (acceso a la pantalla de publicación, escenario 2 y cambios en archivos de CU-04) las resolvió el equipo el 2026-12-01 en el [PR 108](https://github.com/yahirandresd/boleteria-eventos/pull/108#issuecomment-7334080317) y quedan aplicadas arriba.
