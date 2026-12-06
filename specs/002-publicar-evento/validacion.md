# Validación: 002 Publicar evento

- Fecha de ejecución en Colombia · 6 de diciembre de 2026.
- Código verificado · `262004b` (main con T-01 a T-12 de CU-02).
- Entorno · Windows, Python 3.12.5, FastAPI 0.165.0 servido por Uvicorn 0.55.0 en `127.0.0.1:8013` y PostgreSQL 18.7 en Docker (`127.0.0.1:5433`).
- Resultado · Los escenarios 1, 3, 4, 5 y 6 de [spec.md](spec.md) cumplen. El escenario 2 queda pendiente hasta CU-10, en la iteración 2, como dicen el [plan](plan.md) y la nota de T-13 en [tasks.md](tasks.md). Los rechazos no cambian el estado del evento.

## Preparación

Copiar `.env.example` como `.env`: `DATABASE_URL` apunta a `127.0.0.1:5433`, `SIA` usa `SiaSimulado` y `RELOJ` usa `RelojControlable`. PostgreSQL ya estaba arriba con `docker compose up -d`. La aplicación se arrancó con `uvicorn main:app --app-dir src --port 8013`. Con `POST /demostracion/reloj` se adelantó el reloj a 2026-12-10 10:00, hora de Colombia, como pide el antecedente, y para el escenario 5 a 2026-12-20 18:59:59 y luego a 19:00:00. Después de cada cambio, `GET /demostracion/reloj` mostró la hora pedida.

## Datos

La base de demostración es compartida. Ya tiene un «Concierto de fin de año» (`demo-concierto`), así que los eventos de esta validación llevan el sufijo « (T-13)». El sufijo no cambia ninguna regla. Los borradores se registraron con los datos de los antecedentes: inicio 2026-12-20 19:00, «Teatro universitario» y la localidad General con aforo 100 y precio 40000. El evento cancelado del escenario 4 es `demo-cancelado`, de los datos de demostración de CU-04 T-30. Para la reserva se usó el documento ficticio 9000013.

El primer registro se envió con `curl` desde Git Bash y la consola de Windows mandó la «ñ» con otra codificación: el nombre quedó guardado con «a�o» en lugar de «año». El problema estuvo en el cliente de la prueba, no en la aplicación: el registro de CU-01 T-15 guardó la «ñ» bien. Se corrigió solo el nombre de esa fila de prueba con un `UPDATE` manual. Los demás envíos se hicieron con un cliente de Python (`urllib`) que manda el formulario en UTF-8.

## Validación funcional

Cada publicación se envió como `POST /publicacion-evento` con el campo `identificador_evento`, el mismo que manda el botón «Publicar» del resultado del registro. En cada escenario se consultó en PostgreSQL el estado del evento antes y después del envío.

| Escenario | Datos enviados | Resultado | Evidencia |
|---|---|---|---|
| 1. Publicar un evento en borrador | `POST /registro-evento` con «Concierto de fin de año (T-13)», 2026-12-20, 19:00, «Teatro universitario», General 100 × 40000. Después, `POST /publicacion-evento` con `identificador_evento=f08cc6dc89330977b5463ad8c22bd55f`. | Cumple | El registro devolvió HTTP 200. Su pantalla trae el botón «Publicar», un formulario a `/publicacion-evento` con el identificador en un campo oculto. Antes de publicar: `eventos.estado = borrador`, no estaba en `GET /cartelera` y `GET /cartelera/f08cc6dc…` devolvía HTTP 404. La publicación devolvió HTTP 200 con «Evento publicado», «Venta abierta» y estado «Publicado». En PostgreSQL el estado pasó de `borrador` a `publicado`, y la localidad siguió en General 100 / 40000. |
| 1. Aparece en la cartelera | `GET /cartelera` y `GET /cartelera/f08cc6dc89330977b5463ad8c22bd55f`. | Cumple | El listado devolvió HTTP 200 con «Concierto de fin de año (T-13) · 2026-12-20 a las 19:00 · Teatro universitario». El detalle devolvió HTTP 200 con General, precio 40000 pesos y cupo disponible 100. |
| 1. Se pueden reservar sus boletas | `POST /reserva` con el evento, General, 2 boletas, documento 9000013, correo `comprador.t13@example.com` y celular 3000000013. | Cumple | HTTP 200 con «Reserva registrada», estado vigente y valor total de 80000 pesos. `reservas`: `ae27678658ace826c66074c6e3494028`, `vigente`, 2 boletas, 80000, creada a las 10:00 y con vencimiento a las 10:10 del 2026-12-10. Después, el detalle de la cartelera mostró cupo disponible 98. |
| 2. Las localidades no se modifican después de publicar | Ninguno. | Pendiente (iteración 2) | Según el [plan](plan.md#cobertura-de-escenarios) y la nota de T-13, la regla y `EditarEvento` llegan con CU-10 en la iteración 2, y entonces se valida este escenario. Hoy ningún puerto de entrada cambia localidades: en `src/hexagono/puertos/entrada/` no hay `EditarEvento`, y la web solo tiene `POST` en registro, publicación, reserva, pago y el reloj de demostración. Publicar no tocó la localidad: después de publicar, General siguió con aforo 100 en los dos eventos publicados de esta validación. |
| 3. El evento ya está publicado | `POST /publicacion-evento` con el evento del escenario 1, ya publicado. | Cumple | HTTP 400 con «No se pudo publicar», «El evento sigue como estaba: no se cambió nada» y «El evento ya está publicado.» `eventos.estado`: `publicado` antes y después. |
| 4. El evento está cancelado | `POST /publicacion-evento` con `identificador_evento=demo-cancelado`. | Cumple | HTTP 400 con «El evento está cancelado.» `eventos.estado`: `cancelado` antes y después. `GET /cartelera` no lo lista, y `GET /cartelera/demo-cancelado` devolvió HTTP 404 con «Evento no disponible». |
| 5. Ya llegó la hora de inicio | A las 10:00 se registró en borrador «Concierto de fin de año, publicación a la hora de inicio (T-13)» (`63b6d634c6c6aa71140a9dfb43246d4b`). Con el reloj en 2026-12-20 19:00:00, `POST /publicacion-evento` con ese identificador. | Cumple | HTTP 400 con «Ya llegó la hora de inicio del evento.» `eventos.estado`: `borrador` antes y después. |
| 5. Límite exacto (comprobación adicional) | A las 10:00 se registró en borrador «Concierto de fin de año, publicación un segundo antes (T-13)» (`6a89a4492d90384b3d231f5d31062973`). Con el reloj en 2026-12-20 18:59:59, `POST /publicacion-evento`. | Cumple | HTTP 200 con «Evento publicado». `eventos.estado` pasó de `borrador` a `publicado`. Esto confirma que el límite del plan es exacto: un segundo antes se publica y a las 19:00:00 ya no. |
| 6. El evento no existe | `POST /publicacion-evento` con `identificador_evento=no-existe-t13`, y otro con el identificador vacío. | Cumple | Los dos devolvieron HTTP 400 con «El evento no existe.» Hubo 10 eventos antes y después, y ninguna fila `no-existe-t13`. |

### Un rechazo no cambia el estado

Además de comparar el estado antes y después en los escenarios 3 a 6, se comprobó que la transacción del rechazo se revierte y suelta el bloqueo. Justo después de otro rechazo de `demo-cancelado`:

- `pg_stat_activity` mostró solo una conexión de la aplicación, en estado `idle`. Ninguna quedó `idle in transaction`.
- `SELECT ... FOR UPDATE NOWAIT` sobre `demo-cancelado` y sobre el evento del escenario 1 obtuvo las dos filas al instante, con `cancelado` y `publicado`.

### Estado final de la base

En PostgreSQL quedaron tres eventos con el sufijo « (T-13)», cada uno con General 100 / 40000: dos `publicado` (escenario 1 y límite del escenario 5) y uno `borrador` (escenario 5). El evento del escenario 1 tiene además la reserva `ae27678658ace826c66074c6e3494028`. No se borraron ni cambiaron datos ajenos. La única escritura manual fue la corrección del nombre que se explica en «Datos».

## Validación arquitectónica

### Regla de dependencia · Cumple

`src/hexagono/` no importa adaptadores, configuración ni bibliotecas externas. Comando ejecutado en la raíz del repositorio:

```
$ grep -rnE "^\s*(from|import)\s+(adaptadores|configuracion|fastapi|sqlalchemy|jinja2|starlette|psycopg|dotenv|pydantic)" src/hexagono/
(sin resultados; código de salida 1)
```

Como segunda comprobación, se recorrieron con el módulo `ast` de Python los imports de los 50 archivos de `src/hexagono/`. Sus raíces son `__future__`, `abc`, `collections`, `dataclasses`, `datetime`, `enum`, `re`, `types`, `typing` y `hexagono`, y ninguna queda fuera de la biblioteca estándar y del núcleo. Los archivos de CU-02 (`servicio_publicar_evento.py`, `error_publicacion_evento.py`, `publicar_evento.py`, `solicitud_publicacion_evento.py` y `resultado_publicacion_evento.py`) solo importan `abc`, `collections.abc`, `dataclasses` y módulos de `hexagono`.

### La hora viene del puerto `Reloj` · Cumple

- El núcleo no lee la hora del sistema. `grep -rnE "datetime\.now|date\.today|time\.time\(|uuid|secrets|random" src/hexagono/` no devolvió nada.
- [servicio_publicar_evento.py:26](../../src/hexagono/aplicacion/servicio_publicar_evento.py#L26): `evento.publicar(self._reloj.ahora())`. El servicio recibe `Reloj` en su constructor y le pasa la hora al dominio.
- [evento.py:51-59](../../src/hexagono/dominio/evento.py#L51): `Evento.publicar(ahora)` recibe la hora como dato y rechaza si `ahora >= self.inicio`.
- [main.py:98-102](../../src/main.py#L98) le inyecta `reloj=adaptadores.reloj`, el mismo reloj que usan los demás servicios. [configuracion/adaptadores.py:40](../../src/configuracion/adaptadores.py#L40) lo carga con `_cargar_adaptador("RELOJ", Reloj)`.
- Evidencia en ejecución: en el escenario 5 solo cambió la hora del `RelojControlable`, y con ella el resultado: publicó a las 18:59:59 y rechazó a las 19:00:00.

### Lectura con bloqueo (ADR-005) · Cumple

- [servicio_publicar_evento.py:22](../../src/hexagono/aplicacion/servicio_publicar_evento.py#L22): `unidad.eventos.obtener_con_bloqueo(solicitud.identificador_evento)`.
- [repositorio_eventos_postgresql.py:45](../../src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py#L45): `consulta.with_for_update()`, que genera `SELECT ... FOR UPDATE` solo sobre la fila del evento.
- Evidencia en ejecución, escenario 1: otra sesión de `psql` bloqueó la fila con `BEGIN; SELECT ... FOR UPDATE; SELECT pg_sleep(5); COMMIT`. Mientras tanto se envió la publicación. `pg_stat_activity` mostró la conexión de la aplicación con `wait_event_type = Lock` y la consulta `SELECT eventos.identificador, ... FROM eventos WHERE eventos.identificador = $1::VARCHAR FOR UPDATE`. La publicación respondió HTTP 200 en 4,47 s, cuando la otra sesión soltó el bloqueo. Las publicaciones sin espera tardaron unos 0,04 s.

### Unidad de trabajo que revierte si hay rechazo · Cumple

- [servicio_publicar_evento.py:21-28](../../src/hexagono/aplicacion/servicio_publicar_evento.py#L21): todo ocurre dentro de `with self._crear_unidad_de_trabajo() as unidad:`. `ErrorPublicacionEvento` se lanza en la línea 24 (no existe) o dentro de `evento.publicar` (ya publicado, cancelado u hora de inicio), siempre antes de `actualizar_estado` (línea 27) y de `unidad.confirmar()` (línea 28).
- [unidad_de_trabajo_postgresql.py:48-60](../../src/adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py#L48): `__exit__` hace `rollback()` si la transacción sigue activa, es decir, si no se confirmó, y no suprime el error. `confirmar()` (línea 62) hace `commit()`.
- [repositorio_eventos_postgresql.py:90-98](../../src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py#L90): `actualizar_estado` solo escribe la columna `estado`, en la conexión de la transacción que tiene el bloqueo.
- Evidencia en ejecución: en los escenarios 3 a 6 el estado no cambió, y después de un rechazo no quedó ninguna transacción abierta ni ningún bloqueo (ver «Un rechazo no cambia el estado»).

### ADR citados en plan.md

| ADR | Dónde se ve en el código |
|---|---|
| ADR-001 | Puerto de entrada ABC `PublicarEvento` en [publicar_evento.py](../../src/hexagono/puertos/entrada/publicar_evento.py), implementado por `ServicioPublicarEvento` en [servicio_publicar_evento.py](../../src/hexagono/aplicacion/servicio_publicar_evento.py), que solo depende de los puertos de salida `UnidadDeTrabajo` y `Reloj`. La regla de qué estado se puede publicar está en `Evento.publicar`, en [evento.py](../../src/hexagono/dominio/evento.py#L51), y no en la web. |
| ADR-002 | `crear_router_publicacion_evento` en [publicacion_evento.py](../../src/adaptadores/entrada/web/publicacion_evento.py) declara `POST /publicacion-evento` con FastAPI, traduce el formulario a `SolicitudPublicacionEvento` y llama a `publicar_evento.ejecutar`. |
| ADR-003 | [publicacion_evento.html](../../src/adaptadores/entrada/web/plantillas/publicacion_evento.html) presenta con Jinja2 solo `resultado` (nombre, estado e identificador del DTO) o `error`. El botón «Publicar» está en [registro_evento.html](../../src/adaptadores/entrada/web/plantillas/registro_evento.html#L30). |
| ADR-004 | `RepositorioEventosPostgresql.actualizar_estado` usa SQLAlchemy Core (`update(_eventos)...values(estado=...)`) contra PostgreSQL 18.7. |
| ADR-005 | `obtener_con_bloqueo` con `with_for_update()` y la unidad de trabajo `UnidadDeTrabajoPostgresql`, que confirma o revierte. Ver las secciones anteriores. |
| ADR-007 | [configuracion/adaptadores.py:40](../../src/configuracion/adaptadores.py#L40) elige el reloj por la variable `RELOJ` del `.env`. En esta validación fue `RelojControlable`, sin cambiar código. |
| ADR-008 | `Reloj.ahora()` en [reloj.py](../../src/hexagono/puertos/salida/reloj.py) devuelve la hora de Colombia. `RelojControlable` usa la zona `America/Bogota` (UTC-5). [main.py:104-106](../../src/main.py#L104) conecta `/demostracion/reloj` solo si el reloj es controlable. El límite exacto se comprobó en el escenario 5. |
| ADR-009 | La ruta no exige sesión en la iteración 1, según el acuerdo de [plan.md](plan.md#acuerdo-para-la-iteración-1-acceso-a-la-pantalla-de-publicación) (DT-08). El comentario está en [publicacion_evento.py:14](../../src/adaptadores/entrada/web/publicacion_evento.py#L14), y en la validación las publicaciones se hicieron sin cookies ni encabezados de sesión. |
| ADR-010 | El rechazo es `ErrorPublicacionEvento`, del núcleo, en [error_publicacion_evento.py](../../src/hexagono/errores/error_publicacion_evento.py). La web lo captura en [publicacion_evento.py:30](../../src/adaptadores/entrada/web/publicacion_evento.py#L30) y lo convierte en HTTP 400 con el mensaje del motivo. |
| ADR-011 | CU-02 no cambia el esquema: usa la columna `eventos.estado` de [esquema.sql](../../src/datos/esquema.sql), con la restricción `eventos_estado_check` (`borrador`, `publicado`, `cancelado`). El evento cancelado del escenario 4 es `demo-cancelado`, de [cargar_demostracion.py](../../src/datos/cargar_demostracion.py). |

ADR-006 no aplica: CU-02 no usa pasarelas.

### Convenciones de AGENTS.md · Cumple

- Python 3.12: la aplicación corrió con Python 3.12.5.
- Una clase por archivo: `servicio_publicar_evento.py`, `error_publicacion_evento.py`, `publicar_evento.py`, `solicitud_publicacion_evento.py` y `resultado_publicacion_evento.py` tienen una clase cada uno.
- Sin `__init__.py`: `find src -name "__init__.py"` no devuelve nada.
- DTO `dataclass` con tipos simples: `SolicitudPublicacionEvento(identificador_evento: str)` y `ResultadoPublicacionEvento(identificador_evento: str, nombre: str, estado: str)`.
- Puertos como `ABC`: `PublicarEvento` en `puertos/entrada/`; `RepositorioEventos.obtener_con_bloqueo` y `actualizar_estado`, y `Reloj.ahora`, en `puertos/salida/`.
- Pesos enteros: `localidades.precio` = 40000 y el valor de la reserva, 80000, son enteros.
- Nombres del glosario (sección 10 de `docs/arquitectura.md`): `Evento`, `EstadoEvento`, `Localidad`, `aforo` y `Reloj`. `PublicarEvento`, `RepositorioEventos` y `UnidadDeTrabajo` son los nombres de la vista de desarrollo que repite el plan.
- Sin pruebas automatizadas: la validación es esta, escenario por escenario.
