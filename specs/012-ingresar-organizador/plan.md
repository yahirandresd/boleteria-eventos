# Plan: 012 Ingresar como organizador

El plan toma como base la [especificación de CU-12](spec.md) integrada en `main`. No rediseña la arquitectura: aterriza [ADR-009](../../docs/adr/ADR-009-identificacion-y-acceso.md) y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso, y paga la deuda DT-08 de [arquitectura.md](../../docs/arquitectura.md#9-riesgos-y-deuda-técnica).

Según la vista de desarrollo, `IngresarOrganizador` usa `RepositorioOrganizadores` y `VerificadorClave`. Para que el organizador vea sus borradores al llegar a la publicación de eventos (escenarios 1 y 4), este plan agrega a la vista la consulta `ConsultarBorradores`, que usa `RepositorioEventos` y `UnidadDeTrabajo`. La sesión no es un puerto del núcleo: vive en la web del organizador, que según la misma vista es la parte de «pantallas de administración, con sesión» (ADR-009).

## Decisiones que aplican

| ADR | Aplicación en CU-12 |
|---|---|
| ADR-001 | El servicio implementa el puerto de entrada `IngresarOrganizador` y solo depende de puertos de salida. El núcleo decide si el usuario y la contraseña son correctos; no sabe nada de cookies. El control de acceso a las pantallas vive en el adaptador web. |
| ADR-002, ADR-003 | El ingreso es un formulario Jinja2 servido por FastAPI. Las rutas del organizador comprueban la sesión antes de mostrar o de ejecutar cualquier acción. La plantilla usa la plantilla base y el CSS propio, sin librerías de terceros. |
| ADR-004, ADR-005 | El organizador se guarda en la tabla `organizadores` de PostgreSQL, detrás de `RepositorioOrganizadores`. Ingresar solo lee: no bloquea filas ni escribe, así que no abre una transacción de escritura. |
| ADR-007 | `VerificadorClave` y la clave con la que se firma la sesión se cargan por configuración. La clave de firma es una variable nueva, `CLAVE_SESION`. En `.env.example` va un marcador que no sirve como clave; la aplicación no arranca si la variable falta, si conserva el marcador o si tiene menos de 32 caracteres. |
| ADR-008 | El vencimiento de 8 horas se mide con `Reloj.ahora()`: la sesión guarda la hora de ingreso y la web la compara con la hora del reloj. Así el escenario 7 se puede demostrar con el reloj controlable. |
| ADR-009 | La contraseña se guarda con `hashlib.scrypt` y sal, detrás de `VerificadorClave`. La sesión viaja en una cookie firmada, `HttpOnly` y `SameSite=Lax`. La firma usa `hmac` y `hashlib` de la biblioteca estándar de Python, así que no se agrega ninguna dependencia. El comprador sigue sin contraseña (escenario 9). |
| ADR-010 | Un usuario o una contraseña incorrectos son un error del núcleo; la web lo convierte en el mismo mensaje para todos los casos (escenario 2). |
| ADR-011 | El esquema versionado agrega la tabla de organizadores. El script de datos de demostración crea la única cuenta, con usuario y contraseña ficticios (S-01, DT-03). |

ADR-006 no aplica: CU-12 no usa pasarelas.

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los números son los escenarios de [spec.md](spec.md).

### Núcleo

| Capa | Archivos o clases | Escenarios |
|---|---|---|
| Dominio | `src/hexagono/dominio/organizador.py`: `Organizador`, con su usuario y el resumen (hash) de su contraseña. | 1–3 |
| Entrada | `src/hexagono/puertos/entrada/ingresar_organizador.py`: puerto ABC `IngresarOrganizador`. `solicitud_ingreso.py`: DTO con usuario y contraseña. `resultado_ingreso.py`: DTO con el usuario que ingresó. | 1–3 |
| Salida | `src/hexagono/puertos/salida/repositorio_organizadores.py`: `RepositorioOrganizadores`, que busca un organizador por su usuario. `verificador_clave.py`: `VerificadorClave`, que dice si una contraseña coincide con su resumen. | 1–3 |
| Aplicación | `src/hexagono/aplicacion/servicio_ingresar_organizador.py`: `ServicioIngresarOrganizador`. Busca al organizador y verifica la contraseña. Si el usuario no existe, la contraseña no coincide o falta un dato, rechaza con el mismo error. | 1–3 |
| Consulta de borradores | `src/hexagono/puertos/entrada/consultar_borradores.py`: puerto ABC `ConsultarBorradores`. `resultado_borradores.py`: DTO con la lista de borradores; de cada uno, el identificador, el nombre, la fecha, la hora de inicio, el lugar y sus localidades (`DatosLocalidad`). La publicación muestra el nombre y el inicio, y CU-10 usa los datos completos para llenar el formulario de edición. `src/hexagono/aplicacion/servicio_consultar_borradores.py`: `ServicioConsultarBorradores`, que lee los eventos en estado `borrador` sin bloquearlos. `RepositorioEventos` agrega la operación `listar_borradores`. La reutiliza CU-10 para elegir qué borrador editar. | 1, 4 |
| Errores | `src/hexagono/errores/error_ingreso.py`: `ErrorIngreso`, con el mensaje «El usuario o la contraseña no son correctos». | 2 |

No hay contador de intentos fallidos: ningún componente guarda los intentos (escenario 3).

### Adaptadores

| Capa | Archivos o clases | Escenarios |
|---|---|---|
| Persistencia | `src/adaptadores/salida/persistencia/repositorio_organizadores_postgresql.py`: `RepositorioOrganizadoresPostgresql`. | 1–3 |
| Clave | `src/adaptadores/salida/claves/verificador_clave_scrypt.py`: `VerificadorClaveScrypt`, con `hashlib.scrypt`, sal por cuenta y comparación de tiempo constante (`hmac.compare_digest`). | 1–3 |
| Persistencia de borradores | `repositorio_eventos_postgresql.py` implementa `listar_borradores`: lee los eventos en estado `borrador`, sin `FOR UPDATE`. | 1, 4 |
| Web del organizador: publicación | `publicacion_evento.py`: `GET /publicacion-evento` llama a `ConsultarBorradores` y `plantillas/publicacion_evento.html` lista los borradores, cada uno con su botón «Publicar». `POST /publicacion-evento` sigue delegando en `PublicarEvento` como en CU-02; después, con éxito o con rechazo, vuelve a llamar a `ConsultarBorradores`, así que la plantilla recibe `borradores` junto con `resultado` o `error`. La lista ya refleja el evento publicado y el mensaje no se pierde. | 1, 4 |
| Web del organizador: sesión | `src/adaptadores/entrada/web/sesion_organizador.py`: `SesionOrganizador`. Crea la cookie firmada con el usuario y la hora de ingreso, la verifica en cada petición (firma válida y menos de 8 horas según `Reloj`) y la borra al cerrar sesión. Si la cookie falta, está alterada o venció, redirige al ingreso. | 4–8 |
| Web del organizador: ingreso | `src/adaptadores/entrada/web/ingreso.py`: `GET /ingreso` muestra el formulario; `POST /ingreso` llama a `IngresarOrganizador`, crea la sesión y lleva a la publicación de eventos; `POST /salida` cierra la sesión. `plantillas/ingreso.html`: formulario de usuario y contraseña con el mensaje del rechazo. | 1, 2, 8 |
| Web del organizador: rutas protegidas | `registro_evento.py`, `publicacion_evento.py` y `demostracion.py` exigen `SesionOrganizador` en sus rutas `GET` y `POST`. Las rutas del comprador (`cartelera.py`, `reserva.py`, `pago.py`) no cambian. | 4, 5, 6, 7, 9 |
| Esquema y datos | `src/datos/esquema.sql`: tabla `organizadores` (usuario, resumen y sal). `src/datos/cargar_demostracion.py`: crea la cuenta `organizador.demo` con la contraseña ficticia de los antecedentes, usando `VerificadorClaveScrypt` para calcular el resumen. | 1 |
| Composición | `src/configuracion/adaptadores.py`: lee `CLAVE_SESION` y crea el repositorio y el verificador. `src/main.py`: compone `ServicioIngresarOrganizador`, `ServicioConsultarBorradores`, `SesionOrganizador` (con `Reloj`) y la ruta de ingreso, y pasa la sesión a las rutas protegidas. `.env.example`: agrega `CLAVE_SESION=CAMBIAR-POR-UN-SECRETO-PROPIO`, un marcador que la aplicación rechaza. | 1–9 |
| Instalación | `README.md`: explica cómo generar un secreto propio (`python -c "import secrets; print(secrets.token_urlsafe(32))"`) y ponerlo en `CLAVE_SESION`. También explica que las copias existentes de la demostración deben recrear la base para tener la tabla `organizadores`, porque no hay migraciones (DT-06): `docker compose down -v`, `docker compose up -d` y `python src/datos/cargar_demostracion.py`. | 1 |

`VerificadorClave` no se elige por configuración entre varias opciones, porque ADR-009 fija scrypt. `SesionOrganizador` tampoco es un puerto: es parte del adaptador web, igual que las plantillas.

## Flujo

No hay un diagrama de secuencia de CU-12 en `docs/vistas/escenarios/`. El flujo es este:

1. El organizador abre una pantalla protegida sin sesión → `SesionOrganizador` no encuentra una cookie válida → redirige a `GET /ingreso`.
2. Envía usuario y contraseña → `ingreso.py` arma `SolicitudIngreso` → `ServicioIngresarOrganizador` busca al organizador en `RepositorioOrganizadores` y verifica la contraseña con `VerificadorClave`.
3. Si es correcto, `ingreso.py` pide la hora a `Reloj`, crea la cookie firmada y redirige a la publicación de eventos, que lista los borradores con `ConsultarBorradores`. Si no, vuelve a mostrar el formulario con el mensaje del escenario 2.
4. En cada petición protegida, `SesionOrganizador` verifica la firma y que no hayan pasado 8 horas desde el ingreso. Si falla, la ruta no llama a ningún caso de uso: responde con una redirección `303` a `GET /ingreso`. Para un `POST` sin sesión, la operación se rechaza antes de cualquier cambio y el usuario llega al formulario de ingreso por `GET`, así que el evento no cambia (escenarios 4–7).
5. `POST /salida` borra la cookie en ese navegador (escenario 8).

## Datos

- `Organizador`: usuario y resumen de la contraseña. No guarda la contraseña en claro. Hay una sola cuenta, la de demostración.
- Tabla `organizadores`: usuario (clave primaria), resumen y sal.
- `Evento` en estado `borrador`: la consulta devuelve sus datos completos; la publicación de eventos muestra su nombre e inicio. No cambia el esquema de eventos.
- Sesión (solo en la cookie, no en la base): usuario, hora de ingreso y firma. Por eso cerrar sesión no la invalida en el servidor, que es el límite aceptado en la especificación.

## Validación prevista

Para que `validacion.md` deje evidencia observable:

- **Escenario 7:** se usan dos eventos en borrador distintos, uno por fila, porque publicar el primero cambia su estado. Con el reloj controlable se ingresa a las 10:00 y se publica el primero a las 17:59, que queda «publicado». Luego se adelanta el reloj a las 18:00 y se intenta publicar el segundo: se redirige al ingreso y PostgreSQL muestra que sigue en «borrador». Si se prefiere un solo evento, se recargan los datos de demostración entre las dos filas.
- **Escenario 8:** después de `POST /salida`, desde el mismo navegador, `GET /registro-evento` y `POST /registro-evento` redirigen al ingreso, y el conteo de eventos en PostgreSQL no cambia.
- **Escenarios 4–6:** cada ruta protegida (`GET` y `POST` de registro, de publicación y del reloj) se prueba sin cookie y con una cookie alterada. Se registra la redirección al ingreso, que el evento sigue en «borrador» y que la hora del reloj no cambió.
- **Escenario 9:** sin iniciar sesión, `GET /cartelera`, `GET /reserva` y `GET /pago` responden `200`, y se completa una reserva.

## Fuera de alcance

- Registro de nuevos organizadores, cambio y recuperación de contraseña (DT-03).
- Bloqueo tras intentos fallidos (escenario 3).
- Invalidar en el servidor una sesión cerrada.
- Cualquier cambio en lo que hace el comprador.
- La protección de editar (CU-10) y cancelar (CU-09): cada una usa `SesionOrganizador` en su propia ruta y lo comprueba en su propio `validacion.md`.

## Decisiones tomadas en este plan

- **Lista de borradores en la publicación de eventos.** Los escenarios 1 y 4 piden que el organizador vea sus borradores al llegar a la publicación de eventos, y la pantalla de CU-02 no los listaba. Se agrega la consulta `ConsultarBorradores` (núcleo) y la operación `listar_borradores` de `RepositorioEventos`, y se registra en la vista de desarrollo. CU-10 la reutiliza para elegir qué borrador editar.

No quedan decisiones pendientes.
