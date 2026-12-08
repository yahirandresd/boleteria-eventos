# Plan: 001 Registrar evento

El plan toma como base la [especificación de CU-01](spec.md) integrada en `main`. No rediseña la arquitectura: aterriza los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso y reutiliza las piezas que crea CU-04 ([plan](../004-reservar-boletas/plan.md) y [tareas](../004-reservar-boletas/tasks.md)).

## Decisiones que aplican

| ADR | Aplicación en CU-01 |
|---|---|
| ADR-001 | El servicio implementa el puerto de entrada `RegistrarEvento` en el núcleo y solo depende de puertos de salida. Las reglas del registro viven en `dominio/`, no en la web. |
| ADR-002, ADR-003 | La web del organizador recibe el formulario con FastAPI y muestra el resultado o el rechazo con Jinja2. La plantilla solo presenta el DTO de salida y el mensaje del error; no valida reglas del negocio. |
| ADR-004, ADR-005 | El evento y sus localidades se guardan en PostgreSQL con SQLAlchemy Core, dentro de una `UnidadDeTrabajo`: se guardan juntos o no se guarda nada. Registrar no compite por cupo, así que no bloquea la fila del evento (ADR-005 solo bloquea al reservar, aplicar un pago, publicar y cancelar). El nombre de la localidad no se repite dentro de un evento (S-13) y el esquema lo expresa como restricción única, como pide ADR-004 para las reglas de unicidad. Precios en pesos enteros. |
| ADR-007 | `GeneradorCodigos` entrega el identificador del evento. `Reloj` y `GeneradorCodigos` se cargan por configuración con los mismos adaptadores que CU-04. |
| ADR-008 | `Reloj.ahora()` da la fecha y hora actuales, en hora de Colombia, para rechazar un inicio que no sea posterior (S-14). El núcleo no lee la hora del sistema. |
| ADR-009 | La pantalla pertenece a la administración, que según el ADR va con sesión. La sesión llega con CU-12, en la iteración 2; mientras tanto se aplica el acuerdo de abajo. |
| ADR-010 | Los rechazos son errores del núcleo; el adaptador web los convierte en el mensaje que ve el organizador. |
| ADR-011 | El esquema SQL versionado guarda eventos y localidades. Si CU-01 cambia `esquema.sql` después de T-21, la base se recrea (DT-06). |

ADR-006 no aplica: CU-01 no usa pasarelas.

### Acuerdo para la iteración 1: acceso a la pantalla de registro

En la iteración 1, la pantalla de registro funciona sin sesión, porque CU-12 está planeado para la iteración 2. Es deuda técnica y queda registrada como DT-08 en [arquitectura.md](../../docs/arquitectura.md#9-riesgos-y-deuda-técnica):

- **Riesgo:** quien llegue a la pantalla puede registrar eventos. El daño es limitado: un evento en borrador no aparece en la cartelera ni se puede reservar.
- **Cómo se paga:** en la iteración 2, CU-12 pone la sesión en la web del organizador. El núcleo de CU-01 no cambia, porque el control de acceso vive en el adaptador web (ADR-009).
- **Quién la acepta:** la propone el líder de equipo y queda aceptada cuando el gerente de desarrollo apruebe este plan.

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los números de escenario son los de [spec.md](spec.md).

### Piezas nuevas de CU-01

| Capa | Archivos o clases | Escenarios |
|---|---|---|
| Entrada del núcleo | `src/hexagono/puertos/entrada/registrar_evento.py`: puerto ABC `RegistrarEvento`. `solicitud_registro_evento.py`: DTO con nombre, fecha, hora de inicio y lugar (fecha y hora llegan por separado y pueden faltar, para poder decir cuál falta) y la lista de localidades. `datos_localidad.py`: DTO de una localidad (nombre, aforo y precio), usado en la solicitud y en el resultado. `resultado_registro_evento.py`: DTO con el identificador, los datos del evento, su estado y sus localidades. Todos `dataclass` de tipos simples, una clase por archivo. | 1–7 |
| Aplicación | `src/hexagono/aplicacion/servicio_registrar_evento.py`: `ServicioRegistrarEvento`. Comprueba que estén los datos obligatorios, pide la hora a `Reloj` y el identificador a `GeneradorCodigos`, crea el evento en borrador y lo guarda con la unidad de trabajo. | 1–7 |
| Errores | `src/hexagono/errores/error_registro_evento.py`: `ErrorRegistroEvento`, que indica qué dato falta o no es válido (nombre, fecha, hora de inicio, lugar, localidades, aforo, precio, nombre repetido o inicio en el pasado). | 3–7 |
| Web del organizador | `src/adaptadores/entrada/web/plantillas/registro_evento.html`: formulario con los datos del evento y varias localidades, y resultado del registro. `src/adaptadores/entrada/web/registro_evento.py`: traduce el formulario al DTO, llama a `RegistrarEvento` y presenta el resultado o el mensaje del error. | 1–7 |

### Piezas de CU-04 que se reutilizan

CU-01 no vuelve a crear ninguna de estas piezas. La columna «Cambio de CU-01» dice qué agrega, si agrega algo.

| Tarea de CU-04 | Qué hace en CU-04 | Cambio de CU-01 | Escenarios de CU-01 |
|---|---|---|---|
| T-01 `EstadoEvento` (`dominio/estado_evento.py`) | Estados del evento | Ninguno. Usa el estado `borrador` del ciclo de vida de la [vista lógica](../../docs/vistas/01-logica.md). | 1, 2 |
| T-02 `Localidad` (`dominio/localidad.py`) | Nombre, aforo y precio de venta | Agrega las reglas de la localidad: aforo de al menos 1 y precio de al menos 1 peso (S-12). | 1, 2, 5 |
| T-03 `Evento` (`dominio/evento.py`) | La crea CU-04: comprueba que el evento esté a la venta | Agrega la creación de un evento nuevo en `borrador` con sus reglas: al menos una localidad, nombres de localidad sin repetir (S-13) e inicio posterior a la hora actual, que recibe como dato (S-14). | 1, 2, 4, 6, 7 |
| T-14 `RepositorioEventos` (`puertos/salida/repositorio_eventos.py`) | Leer y bloquear el evento | Agrega `agregar(evento)` para guardar un evento nuevo con sus localidades. | 1, 2 |
| T-16 `UnidadDeTrabajo` (`puertos/salida/unidad_de_trabajo.py`) | Agrupar los repositorios en una transacción | Ninguno. CU-01 la abre, usa su repositorio de eventos y confirma; si algo falla, revierte. | 1–7 |
| T-18 `Reloj` (`puertos/salida/reloj.py`) | Entregar la hora | Ninguno. | 7 |
| T-19 `GeneradorCodigos` (`puertos/salida/generador_codigos.py`) | Identificador aleatorio de la reserva | Ninguno si su operación sirve para cualquier identificador. CU-01 la usa para el evento y, si T-02 y T-21 le dan a la localidad un identificador propio, también para cada localidad. | 1, 2 |
| T-21 Esquema (`datos/esquema.sql`) | Tablas de eventos, localidades y reservas | Completa lo que CU-04 no necesita: nombre y lugar del evento, si faltan, y la restricción única del nombre de la localidad dentro de su evento. | 1, 2, 6 |
| T-22 `RepositorioEventosPostgresql` (`adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`) | Leer y bloquear el evento en PostgreSQL | Implementa `agregar`: inserta el evento y sus localidades en la transacción de la unidad de trabajo. | 1, 2 |
| T-24 `UnidadDeTrabajoPostgresql` (`adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py`) | Confirmar o revertir la transacción | Ninguno. | 1–7 |
| T-27 `RelojSistema` (`adaptadores/salida/reloj/reloj_sistema.py`) | Hora de Colombia | Ninguno. | 7 |
| T-29 `GeneradorCodigosSeguro` (`adaptadores/salida/codigos/generador_codigos_seguro.py`) | Identificador aleatorio con `secrets` | Ninguno. | 1, 2 |

Para componer la aplicación, CU-01 también toca dos piezas de CU-04 fuera de la lista anterior: usa sin cambios `src/configuracion/adaptadores.py` (T-34) y agrega en `src/main.py` (T-35) el servicio `ServicioRegistrarEvento` y la ruta de la web del organizador.

### Dependencias por etapa

CU-01 no espera a que CU-04 esté conectado para empezar: cada etapa necesita solo las tareas de su fila.

| Etapa de CU-01 | Qué se puede hacer | Tareas de CU-04 que necesita |
|---|---|---|
| 1. Núcleo | Cambios en `Localidad` y `Evento`, operación `agregar` en el puerto, DTO, error, puerto de entrada y servicio. Solo dominio y puertos, sin adaptadores. | T-01, T-02, T-03, T-14, T-16, T-18 y T-19. También T-15, porque T-16 depende de él. |
| 2. Persistencia y adaptadores | Esquema, `agregar` en PostgreSQL y uso de la unidad de trabajo, el reloj y el generador reales. | T-21, T-22, T-24, T-27 y T-29. También T-23, porque T-24 depende de él. |
| 3. Web y composición | Pantalla de registro y conexión en `main.py`. La plantilla y su ruta se pueden escribir desde la etapa 1; solo la conexión espera a T-34 y T-35. | T-34 y T-35. |
| 4. Validación | Recorrer los escenarios en `validacion.md`. | T-28 y T-33, porque la spec supone que la fecha actual es 2026-12-10 10:00 y hay que adelantar el reloj controlable. Para el escenario 1 completo, también CU-03 («no aparece en la cartelera») y CU-04 («no se pueden reservar boletas»). |

### Cobertura de escenarios

| Escenario | Dónde se cumple |
|---|---|
| 1. Registro con dos localidades | `Evento` (T-03) nace en `borrador` con sus localidades; `ServicioRegistrarEvento` lo guarda con `agregar` (T-14, T-22) en la unidad de trabajo (T-16, T-24); el resultado se muestra en `registro_evento.html`. Que no esté en la cartelera ni se pueda reservar lo garantizan el estado `borrador` y las reglas de CU-03 y de `Evento` (T-03). |
| 2. Una sola localidad | Igual que el 1, con la lista de una localidad. |
| 3. Falta un dato obligatorio | `ServicioRegistrarEvento` revisa nombre, fecha, hora de inicio y lugar antes de crear el evento; `ErrorRegistroEvento` dice cuál falta. |
| 4. Sin localidades | Regla de `Evento` (T-03, cambio de CU-01); `ErrorRegistroEvento`. |
| 5. Aforo o precio no válidos | Regla de `Localidad` (T-02, cambio de CU-01); `ErrorRegistroEvento` dice qué campo. |
| 6. Nombre de localidad repetido | Regla de `Evento` (T-03, cambio de CU-01) y restricción única en `esquema.sql` (T-21); `ErrorRegistroEvento` dice el nombre. |
| 7. Inicio en el pasado | `Reloj.ahora()` (T-18, T-27) y regla de `Evento` (T-03, cambio de CU-01); `ErrorRegistroEvento`. |

En los escenarios 3 a 7 el error se produce antes de llamar a `agregar`, y la unidad de trabajo revierte si algo falla después: no se guarda ningún evento.

## Flujo

No hay diagrama de secuencia para CU-01: los escenarios ESC-01 a ESC-06 de [drivers.md](../../docs/drivers.md#6-escenarios-1) cubren solo casos primarios. Este flujo sigue la especificación.

1. La web del organizador recibe el formulario y lo traduce al DTO de solicitud. Un campo vacío llega como dato faltante. La web no aplica reglas: solo traduce.
2. El servicio comprueba que estén nombre, fecha, hora de inicio y lugar. Si falta uno, rechaza indicando cuál (escenario 3).
3. El servicio pide la hora a `Reloj` y un identificador a `GeneradorCodigos`.
4. El servicio crea las localidades y el evento en `borrador`. El dominio rechaza aforo menor que 1, precio menor que 1 peso, ninguna localidad, nombres repetidos o un inicio que no sea posterior a la hora actual (escenarios 4 a 7).
5. El servicio abre la unidad de trabajo, guarda el evento con `agregar` y confirma. Si algo falla, la unidad de trabajo revierte.
6. El servicio devuelve el DTO de resultado y la web muestra el evento registrado en borrador con sus localidades. Ante un `ErrorRegistroEvento`, la web muestra el mensaje y vuelve al formulario.

## Datos

- `Evento`: identificador, nombre, inicio (fecha y hora de inicio, en hora de Colombia), lugar, estado y localidades. Lo crea T-03; CU-01 le agrega la creación en borrador.
- `EstadoEvento`: CU-01 solo usa `borrador`.
- `Localidad`: nombre, aforo y precio en pesos enteros. La crea T-02; CU-01 le agrega las reglas de aforo y precio.

## Fuera de alcance

- Publicar el evento (CU-02) y mostrarlo en la cartelera (CU-03).
- Editar un evento en borrador, incluidas sus localidades (CU-10). Eliminar un borrador no está previsto en ningún caso de uso: se cancela con CU-09 (acuerdo de la revisión del PR #299).
- Iniciar sesión como organizador y proteger la administración (CU-12).
- Reservar boletas (CU-04).
- Cargar eventos de demostración: lo hace T-30 de CU-04.

## Decisiones pendientes

- **Cambios en archivos de CU-04.** CU-01 agrega reglas a `Localidad` (T-02) y a `Evento` (T-03), la operación `agregar` a `RepositorioEventos` (T-14) y su implementación (T-22), columnas y una restricción a `esquema.sql` (T-21), y una ruta a `main.py` (T-35). Las tareas T-21 a T-30 son de quien escribe este plan; las demás no. Antes de pasar a `tasks.md` hay que acordar con quienes hacen T-02, T-03, T-14 y T-35 que esos cambios llegan en tareas de CU-01, después de las suyas, y no dentro de ellas.
