# Validación: 001 Registrar evento

- Fecha de ejecución en Colombia · 5 de diciembre de 2026. La validación arquitectónica se hizo el 6 de diciembre sobre el mismo código.
- Código verificado · `32a178b` (main con T-01 a T-14 de CU-01).
- Entorno · Windows, Python 3.12.5, FastAPI servido por Uvicorn 0.55.0 en `127.0.0.1:8015` y PostgreSQL 18.7 en Docker (`127.0.0.1:5433`).
- Resultado · Los siete escenarios de [spec.md](spec.md) cumplieron, incluidas las cuatro filas del escenario 3 y las cuatro del escenario 5. El evento registrado en borrador no aparece en la cartelera y no se puede reservar. La validación arquitectónica cumple: regla de dependencia, ADR del plan y convenciones de AGENTS.md.

## Validación funcional

### Preparación

Copiar `.env.example` como `.env`, con `DATABASE_URL` apuntando a `127.0.0.1:5433`, `SIA` con `SiaSimulado` y `RELOJ` con `RelojControlable`. Levantar PostgreSQL con `docker compose up -d --wait` y arrancar la aplicación con `uvicorn main:app --app-dir src --port 8015`. Adelantar el reloj desde `/demostracion/reloj` hasta el 10 de diciembre de 2026 a las 10:00, hora de Colombia, como pide el antecedente de la especificación. La pantalla del reloj confirmó «2026-12-10 10:00:00» antes y después de los escenarios.

### Datos

Se usaron los datos de la especificación: fecha 2026-12-20, hora de inicio 19:00, lugar «Teatro universitario» y las localidades de cada escenario. La base de demostración es compartida y ya tiene un evento «Concierto de fin de año» (`demo-concierto`), así que a cada nombre de evento se le agregó « (T-15)» para distinguir los registros de esta validación. El sufijo no cambia ninguna regla del caso de uso. Para la reserva de la comprobación adicional se usó el documento ficticio 9000015.

### Cómo se ejecutó

Cada escenario se envió como `POST /registro-evento` con los mismos campos del formulario (`nombre`, `fecha`, `hora_inicio`, `lugar` y los campos repetidos `nombre_localidad`, `aforo_localidad` y `precio_localidad`). Antes y después de cada envío se contaron los eventos y las localidades en PostgreSQL. En los registros aceptados se consultaron el evento y sus localidades por el identificador que muestra la pantalla de resultado.

Antes del primer envío había 7 eventos y 14 localidades en la base. Después de los dos registros aceptados quedaron 9 eventos y 17 localidades, y ese conteo no cambió con ninguno de los once rechazos.

### Escenarios

| Escenario | Datos enviados | Resultado esperado | Resultado obtenido | Evidencia en PostgreSQL |
|---|---|---|---|---|
| 1. Registro con dos localidades | «Concierto de fin de año (T-15)», 2026-12-20, 19:00, «Teatro universitario». General 100 × 40000 y Preferencial 20 × 80000. | Evento en borrador con las dos localidades. | Cumple. HTTP 200 con la pantalla «Evento registrado», estado borrador e identificador `cbff7e80d366979b20a62aaabdc37cf4`. | `eventos`: estado `borrador`, inicio 2026-12-20 19:00 en Colombia, lugar «Teatro universitario». `localidades`: General 100 / 40000 y Preferencial 20 / 80000. Conteo de 7 / 14 a 8 / 16. |
| 1. No aparece en la cartelera | `GET /cartelera` y `GET /cartelera/cbff7e80d366979b20a62aaabdc37cf4`. | El evento en borrador no se muestra. | Cumple. El listado devolvió HTTP 200 sin el nombre ni el identificador del evento. El detalle devolvió HTTP 404 con «Evento no disponible». | No aplica: solo lectura. |
| 1. No se puede reservar | `POST /reserva` con el evento, General, 1 boleta y el documento 9000015. | La reserva se rechaza. | Cumple. HTTP 400 con «El evento no está a la venta». | 0 reservas del evento. |
| 2. Registro con una sola localidad | «Evento con una localidad (T-15)». General 50 × 15000. | Evento en borrador con una localidad. | Cumple. HTTP 200, estado borrador, identificador `0eae7c0ec20a7a517078e3f3019e17d4`. | `eventos`: estado `borrador`. `localidades`: General 50 / 15000. Conteo de 8 / 16 a 9 / 17. |
| 3. Falta el nombre | Nombre vacío y los demás datos completos, con General 100 × 40000. | Rechazo indicando que falta el nombre. | Cumple. HTTP 400: «Falta el dato obligatorio "nombre".» | Conteo 9 / 17 antes y después. |
| 3. Falta la fecha | Fecha vacía. | Rechazo indicando que falta la fecha. | Cumple. HTTP 400: «Falta el dato obligatorio "fecha".» | Conteo 9 / 17 antes y después. |
| 3. Falta la hora de inicio | Hora de inicio vacía. | Rechazo indicando que falta la hora de inicio. | Cumple. HTTP 400: «Falta el dato obligatorio "hora de inicio".» | Conteo 9 / 17 antes y después. |
| 3. Falta el lugar | Lugar vacío. | Rechazo indicando que falta el lugar. | Cumple. HTTP 400: «Falta el dato obligatorio "lugar".» | Conteo 9 / 17 antes y después. |
| 4. Sin localidades | «Evento sin localidades (T-15)» sin ningún campo de localidad. | Rechazo por falta de localidades. | Cumple. HTTP 400: «Se requiere al menos una localidad.» | Conteo 9 / 17 antes y después. |
| 5. Aforo 0 | General, aforo 0, precio 40000. | Rechazo por aforo no válido. | Cumple. HTTP 400: «El aforo de la localidad "General" no es válido: debe ser de al menos 1.» | Conteo 9 / 17 antes y después. |
| 5. Aforo -5 | General, aforo -5, precio 40000. | Rechazo por aforo no válido. | Cumple. HTTP 400 con el mismo mensaje de aforo. | Conteo 9 / 17 antes y después. |
| 5. Precio -1 | General, aforo 100, precio -1. | Rechazo por precio no válido. | Cumple. HTTP 400: «El precio de la localidad "General" no es válido: debe ser de al menos 1 peso.» | Conteo 9 / 17 antes y después. |
| 5. Precio 0 | General, aforo 100, precio 0. | Rechazo por precio no válido (S-12). | Cumple. HTTP 400 con el mismo mensaje de precio. | Conteo 9 / 17 antes y después. |
| 6. Nombre de localidad repetido | Dos localidades «General»: 100 × 40000 y 20 × 80000. | Rechazo indicando que «General» está repetido (S-13). | Cumple. HTTP 400: «El nombre de localidad "General" está repetido.» | Conteo 9 / 17 antes y después. |
| 7. Inicio en el pasado | Fecha 2026-12-09, hora 19:00, con el reloj en 2026-12-10 10:00. | Rechazo porque el inicio debe ser posterior a la hora actual (S-14). | Cumple. HTTP 400: «La fecha y hora de inicio deben ser posteriores a las actuales.» | Conteo 9 / 17 antes y después. |

Al terminar, los únicos eventos con el sufijo « (T-15)» en PostgreSQL son los dos aceptados, ambos en `borrador`. Se dejaron en la base porque no afectan la cartelera ni las reservas de otros eventos.

## Validación arquitectónica

Se revisó el código de la rama sobre `32a178b` con Python 3.12. Las comprobaciones de abajo se ejecutaron desde la raíz del repositorio.

### Comprobaciones ejecutadas

- **Imports prohibidos en el núcleo.** `grep -rnE "^\s*(from|import)\s+(adaptadores|configuracion|fastapi|sqlalchemy|jinja2|starlette|psycopg|dotenv|uvicorn)" src/hexagono/` no devolvió ninguna línea (código de salida 1).
- **Imports con el analizador de Python.** Un recorrido con `ast` de los 50 archivos de `src/hexagono/` encontró estos módulos raíz: `__future__`, `abc`, `collections`, `dataclasses`, `datetime`, `enum`, `hexagono`, `re`, `types` y `typing`. Ninguno queda fuera de `hexagono` y de la biblioteca estándar.
- **Hora del sistema en el núcleo.** `grep -rnE "datetime\.(now|today|utcnow)|time\.time\(|date\.today" src/hexagono/` no devolvió ninguna línea.
- **Reloj en ejecución.** La validación funcional se hizo el 5 de diciembre con el reloj controlable en el 10 de diciembre a las 10:00. El escenario 7 rechazó un inicio el 9 de diciembre a las 19:00. Con la hora del sistema ese inicio habría sido futuro y se habría aceptado, así que el núcleo usó la hora del puerto `Reloj`.
- **Generador de códigos en ejecución.** Los dos eventos aceptados recibieron identificadores de 32 caracteres hexadecimales en minúscula (`cbff7e80d366979b20a62aaabdc37cf4` y `0eae7c0ec20a7a517078e3f3019e17d4`), el formato de `GeneradorCodigosSeguro`.
- **Unidad de trabajo en PostgreSQL.** Un script fuera del repositorio abrió `UnidadDeTrabajoPostgresql` y llamó a `eventos.agregar` con un evento de identificador `t15-atomicidad` y dos localidades «General». El evento se armó sin `Evento.crear`, para que fallara la base y no el dominio. La inserción del evento pasó y la de las localidades falló con `IntegrityError` por la restricción `localidades_identificador_evento_nombre_key`. Después, PostgreSQL tenía 0 eventos y 0 localidades con ese identificador: la unidad de trabajo revirtió también el evento.

### Resultado

- **Regla de dependencia · Cumple.** `src/hexagono/` solo importa el propio núcleo y la biblioteca estándar, según las comprobaciones anteriores. [ServicioRegistrarEvento](../../src/hexagono/aplicacion/servicio_registrar_evento.py) recibe por constructor `crear_unidad_de_trabajo`, `Reloj` y `GeneradorCodigos`, y no conoce sus adaptadores.
- **ADR-001 · Cumple.** El servicio implementa el puerto de entrada [RegistrarEvento](../../src/hexagono/puertos/entrada/registrar_evento.py), que es un `ABC`. Las reglas viven en el dominio: `Localidad.crear` en [localidad.py](../../src/hexagono/dominio/localidad.py) rechaza aforo y precio menores que 1 (S-12). `Evento.crear` en [evento.py](../../src/hexagono/dominio/evento.py) exige al menos una localidad, rechaza nombres repetidos (S-13) y un inicio que no sea posterior a `ahora` (S-14), y crea el evento en `EstadoEvento.BORRADOR`.
- **ADR-002 y ADR-003 · Cumple.** [registro_evento.py](../../src/adaptadores/entrada/web/registro_evento.py) recibe el formulario con FastAPI en `crear_router_registro_evento`. Solo traduce: un campo vacío llega como `None` y las filas de localidad pasan a `DatosLocalidad`. [registro_evento.html](../../src/adaptadores/entrada/web/plantillas/registro_evento.html) presenta con Jinja2 el `ResultadoRegistroEvento` o el mensaje del error, sin reglas del negocio.
- **ADR-004 y ADR-005 · Cumple.** En `ServicioRegistrarEvento.ejecutar` el guardado va dentro de `with self._crear_unidad_de_trabajo() as unidad`, con `unidad.eventos.agregar(evento)` y `unidad.confirmar()`. `RepositorioEventosPostgresql.agregar`, en [repositorio_eventos_postgresql.py](../../src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py), inserta el evento y luego sus localidades con SQLAlchemy Core sobre la conexión de la transacción. Si no se confirma, `__exit__` de [UnidadDeTrabajoPostgresql](../../src/adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py) revierte, como mostró la prueba de `t15-atomicidad`. Registrar no bloquea la fila del evento, como pide ADR-005. [esquema.sql](../../src/datos/esquema.sql) expresa S-13 con `UNIQUE (identificador_evento, nombre)` y guarda aforo y precio como `INTEGER`.
- **ADR-007 · Cumple.** `ServicioRegistrarEvento.ejecutar` pide el identificador con `self._generador_codigos.generar()`. [GeneradorCodigosSeguro](../../src/adaptadores/salida/codigos/generador_codigos_seguro.py) lo produce con `secrets.token_hex(16)`. `cargar_adaptadores` en [configuracion/adaptadores.py](../../src/configuracion/adaptadores.py) carga `Reloj` desde la variable `RELOJ` y entrega el mismo generador que usa CU-04. [main.py](../../src/main.py) compone `ServicioRegistrarEvento` con esos adaptadores e incluye la ruta del organizador.
- **ADR-008 · Cumple.** `ServicioRegistrarEvento.ejecutar` obtiene la hora con `self._reloj.ahora()` y se la pasa a `Evento.crear`, que compara `inicio <= ahora`. El inicio se arma con la zona horaria que entrega el reloj, la de Colombia. La comprobación del escenario 7 con el reloj controlable lo confirma en ejecución.
- **ADR-009 · Cumple con la deuda aceptada.** La pantalla funciona sin sesión en la iteración 1, según el acuerdo del plan. Está registrado como DT-08 en [arquitectura.md](../../docs/arquitectura.md) y se paga con CU-12.
- **ADR-010 · Cumple.** Los rechazos son `ErrorRegistroEvento`, del núcleo. La ruta lo captura y responde HTTP 400 con el mensaje en la misma pantalla, como se vio en los once rechazos.
- **ADR-011 · Cumple.** `esquema.sql` está versionado y [docker-compose.yml](../../docker-compose.yml) lo aplica al crear la base. La base de la validación ya tenía la restricción única de localidades.
- **Convenciones de AGENTS.md · Cumple.**
  - Python 3.12: la validación usó Python 3.12.5.
  - Una clase por archivo: lo cumplen los archivos de CU-01 en `src/hexagono/`, como el servicio, el error, el puerto, los tres DTO, `Evento` y `Localidad`. También lo cumple el repositorio PostgreSQL.
  - Sin `__init__.py`: `find src -name __init__.py` no encontró ninguno.
  - DTO como `dataclass` con tipos simples: `SolicitudRegistroEvento`, `DatosLocalidad` y `ResultadoRegistroEvento` usan `str`, `int`, `None` y listas de `DatosLocalidad`.
  - Pesos enteros: `Localidad.precio` es `int`, el precio mínimo es 1 peso y la columna `precio` es `INTEGER`.
  - Nombres en español según el glosario: los términos Evento, Estado del evento, Localidad, Aforo y Reloj aparecen en el código como `Evento`, `EstadoEvento`, `Localidad`, `aforo` y `Reloj`.
  - Sin pruebas automatizadas: los scripts de esta validación no se agregaron al repositorio.
