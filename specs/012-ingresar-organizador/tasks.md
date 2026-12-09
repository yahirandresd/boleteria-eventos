# Tareas: 012 Ingresar como organizador

Base: [especificación](spec.md) y [plan aprobado](plan.md). Todas las tareas son de la iteración 2. El reparto del issue #13 se ajusta para equilibrar la carga: `yahirandresd` coordina CU-12 y desarrolla T-05, T-06, T-08, T-10 a T-12 y T-14 a T-28; `SotoCarlos12` desarrolla T-01 a T-04, T-07, T-09, T-13, T-18 y T-29; `jesucr1st0` hace la revisión técnica.

| Responsable | Issue #13 | Este desglose |
|---|---|---|
| `yahirandresd` | 2,5 h | 3,8 h |
| `SotoCarlos12` | 1 h | 2,2 h |
| `jesucr1st0` | 0,5 h | 0,5 h (revisión técnica del plan y de este desglose, sin tarea propia) |
| **Total** | **4 h** | **6,5 h** |

La diferencia frente al reparto inicial viene del desglose aprobado. La redistribución de T-01 a T-04, T-07, T-09, T-13 y T-18 traslada 1,2 h a Carlos y deja a Yahir la coordinación, las plantillas y las tareas de integración de CU-12. Algo más de 1 h corresponde a la lista de borradores (`ConsultarBorradores`: T-09 a T-12, T-16 y T-21), que también usa CU-10. Las tareas de seguridad (T-14, T-18 y T-25) se estiman aparte.

Las tareas siguen las capas de adentro hacia afuera: núcleo, infraestructura, web del organizador, composición y validación. Algunas cambian archivos que también cambian CU-09 y CU-10 (`repositorio_eventos.py`, `repositorio_eventos_postgresql.py`, `esquema.sql`, `cargar_demostracion.py` y `main.py`); conviene no tenerlas abiertas a la vez.

**Integración conjunta.** T-11 agrega el método abstracto `listar_borradores` a `RepositorioEventos`, que ya usa la aplicación. Si se integrara sola, `RepositorioEventosPostgresql` quedaría incompleto y la aplicación fallaría al crearlo. Por eso T-11 y T-16 van en el mismo PR, con un commit por tarea, y antes de unirlo se comprueba que la aplicación arranca.

## Etapa 1: núcleo

- [x] T-01 Definir el rechazo del ingreso
      Archivos: `src/hexagono/errores/error_ingreso.py`
      Escenarios: 2
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: `ErrorIngreso` con un solo mensaje, «El usuario o la contraseña no son correctos», para no revelar cuál de los dos datos falló.

- [x] T-02 Modelar al organizador
      Archivos: `src/hexagono/dominio/organizador.py`
      Escenarios: 1–3
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: usuario y resumen de la contraseña, con su sal. Nunca la contraseña en claro.

- [x] T-03 Definir la solicitud de ingreso
      Archivos: `src/hexagono/puertos/entrada/solicitud_ingreso.py`
      Escenarios: 1–3
      Depende de: ninguna
      Estimación: 0,1 h

- [x] T-04 Definir el resultado del ingreso
      Archivos: `src/hexagono/puertos/entrada/resultado_ingreso.py`
      Escenarios: 1
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: solo el usuario que ingresó.

- [x] T-05 Definir el puerto IngresarOrganizador
      Archivos: `src/hexagono/puertos/entrada/ingresar_organizador.py`
      Escenarios: 1–3
      Depende de: T-03, T-04
      Estimación: 0,1 h

- [x] T-06 Definir el puerto RepositorioOrganizadores
      Archivos: `src/hexagono/puertos/salida/repositorio_organizadores.py`
      Escenarios: 1–3
      Depende de: T-02
      Estimación: 0,1 h
      Nota: buscar un organizador por su usuario.

- [x] T-07 Definir el puerto VerificadorClave
      Archivos: `src/hexagono/puertos/salida/verificador_clave.py`
      Escenarios: 1–3
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: dice si una contraseña coincide con un resumen y su sal.

- [x] T-08 Implementar el ingreso del organizador
      Archivos: `src/hexagono/aplicacion/servicio_ingresar_organizador.py`
      Escenarios: 1–3
      Depende de: T-01, T-02, T-05, T-06, T-07
      Estimación: 0,25 h
      Nota: si falta el usuario o la contraseña, si el usuario no existe o si la contraseña no coincide, rechaza con el mismo `ErrorIngreso`. No guarda ni cuenta los intentos fallidos (escenario 3).

- [x] T-09 Definir el resultado de la consulta de borradores
      Archivos: `src/hexagono/puertos/entrada/resultado_borradores.py`
      Escenarios: 1, 4
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: de cada borrador, el identificador, el nombre, la fecha, la hora de inicio, el lugar y sus localidades (`DatosLocalidad`), para que CU-10 llene el formulario de edición.

- [x] T-10 Definir el puerto ConsultarBorradores
      Archivos: `src/hexagono/puertos/entrada/consultar_borradores.py`
      Escenarios: 1, 4
      Depende de: T-09
      Estimación: 0,1 h

- [x] T-11 Agregar la lectura de borradores al repositorio de eventos
      Archivos: `src/hexagono/puertos/salida/repositorio_eventos.py`
      Escenarios: 1, 4
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: operación `listar_borradores`, sin bloqueo. Se integra junto con T-16.

- [x] T-12 Implementar la consulta de borradores
      Archivos: `src/hexagono/aplicacion/servicio_consultar_borradores.py`
      Escenarios: 1, 4
      Depende de: T-10, T-11
      Estimación: 0,25 h
      Nota: lee con `UnidadDeTrabajo` y no cambia nada.

## Etapa 2: infraestructura

- [x] T-13 Crear la tabla de organizadores
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: usuario (clave primaria), resumen y sal.

- [x] T-14 Verificar contraseñas con scrypt
      Archivos: `src/adaptadores/salida/claves/verificador_clave_scrypt.py`
      Escenarios: 1–3
      Depende de: T-07
      Estimación: 0,25 h
      Nota: seguridad. `hashlib.scrypt` con sal por cuenta y comparación de tiempo constante (`hmac.compare_digest`). Ofrece también cómo calcular el resumen y la sal, para los datos de demostración.

- [x] T-15 Buscar organizadores en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_organizadores_postgresql.py`
      Escenarios: 1–3
      Depende de: T-06, T-13
      Estimación: 0,25 h

- [x] T-16 Listar los borradores en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`
      Escenarios: 1, 4
      Depende de: T-11
      Estimación: 0,25 h
      Nota: eventos en estado `borrador` con sus localidades, sin `FOR UPDATE`. Se integra junto con T-11 y se comprueba que la aplicación arranca.

- [x] T-17 Crear la cuenta de demostración
      Archivos: `src/datos/cargar_demostracion.py`
      Escenarios: 1
      Depende de: T-13, T-14
      Estimación: 0,25 h
      Nota: crea `organizador.demo` con la contraseña ficticia de los antecedentes (S-01, DT-03). Guarda solo el resumen y la sal.

## Etapa 3: web del organizador

- [x] T-18 Firmar y verificar la sesión del organizador
      Archivos: `src/adaptadores/entrada/web/sesion_organizador.py`
      Escenarios: 4–8
      Depende de: ninguna
      Estimación: 0,5 h
      Nota: seguridad. Cookie con el usuario y la hora de ingreso, firmada con `hmac` y `hashlib`, `HttpOnly` y `SameSite=Lax`. La firma se compara en tiempo constante. Con cookie ausente, alterada o con 8 horas o más según `Reloj`, responde `303` a `GET /ingreso` antes de llamar a cualquier caso de uso. Al cerrar sesión borra la cookie.

- [x] T-19 Crear la pantalla de ingreso
      Archivos: `src/adaptadores/entrada/web/plantillas/ingreso.html`
      Escenarios: 1, 2
      Depende de: ninguna
      Estimación: 0,25 h
      Nota: usuario y contraseña con la plantilla base y el CSS propio. Muestra el mensaje del rechazo y no devuelve la contraseña escrita.

- [x] T-20 Conectar el ingreso y la salida
      Archivos: `src/adaptadores/entrada/web/ingreso.py`
      Escenarios: 1, 2, 8
      Depende de: T-05, T-18, T-19
      Estimación: 0,25 h
      Nota: `GET /ingreso`, `POST /ingreso` (crea la sesión y lleva a la publicación de eventos) y `POST /salida`.

- [x] T-21 Listar los borradores en la publicación de eventos
      Archivos: `src/adaptadores/entrada/web/plantillas/publicacion_evento.html`
      Escenarios: 1, 4, 8
      Depende de: T-09
      Estimación: 0,25 h
      Nota: cada borrador con su botón «Publicar», el mensaje del resultado o del error y el botón «Cerrar sesión».

- [ ] T-22 Proteger la publicación de eventos y mostrar los borradores
      Archivos: `src/adaptadores/entrada/web/publicacion_evento.py`
      Escenarios: 1, 4, 6, 7
      Depende de: T-10, T-18, T-21
      Estimación: 0,25 h
      Nota: `GET` y `POST` exigen sesión. Después de publicar o de un rechazo vuelve a llamar a `ConsultarBorradores`.
      Avance: el router ya protege la publicación y consulta los borradores si los recibe (PR #526); se marca y se cierra cuando T-26 (#430) los conecte desde main.py.

- [ ] T-23 Proteger el registro de eventos
      Archivos: `src/adaptadores/entrada/web/registro_evento.py`
      Escenarios: 4, 8
      Depende de: T-18
      Estimación: 0,1 h
      Nota: `GET` y `POST` exigen sesión. Paga DT-08 junto con T-22.
      Avance: el router ya revisa la sesión si la recibe (PR #502); se marca y se cierra cuando T-26 (#430) se la pase desde main.py.

- [ ] T-24 Proteger el reloj de demostración
      Archivos: `src/adaptadores/entrada/web/demostracion.py`
      Escenarios: 5
      Depende de: T-18
      Estimación: 0,1 h
      Nota: `GET` y `POST /reloj` exigen sesión; sin ella, la hora no cambia.
      Avance: el router ya revisa la sesión si la recibe (PR #502); se marca y se cierra cuando T-26 (#430) se la pase desde main.py.

## Etapa 4: composición

- [x] T-25 Leer y validar la clave de sesión
      Archivos: `src/configuracion/adaptadores.py`
      Escenarios: 1–9
      Depende de: T-14, T-15
      Estimación: 0,25 h
      Nota: seguridad. Lee `CLAVE_SESION` y no arranca si falta, si conserva el marcador o si tiene menos de 32 caracteres. Crea el repositorio de organizadores y el verificador.

- [ ] T-26 Componer el ingreso y las rutas protegidas
      Archivos: `src/main.py`
      Escenarios: 1–9
      Depende de: T-08, T-12, T-16, T-20, T-22, T-23, T-24, T-25
      Estimación: 0,25 h
      Nota: arma `ServicioIngresarOrganizador`, `ServicioConsultarBorradores` y `SesionOrganizador` con `Reloj`. Las rutas del comprador no cambian (escenario 9).

- [ ] T-27 Agregar el marcador de la clave de sesión
      Archivos: `.env.example`
      Escenarios: 1
      Depende de: T-25
      Estimación: 0,1 h
      Nota: `CLAVE_SESION=CAMBIAR-POR-UN-SECRETO-PROPIO`, que la aplicación rechaza.

- [ ] T-28 Explicar la clave de sesión y la recreación de la base
      Archivos: `README.md`
      Escenarios: 1
      Depende de: T-17, T-27
      Estimación: 0,1 h
      Nota: generar el secreto con `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Recrear la base para tener la tabla `organizadores` (DT-06): `docker compose down -v`, `docker compose up -d` y `python src/datos/cargar_demostracion.py`.

## Etapa 5: validación

- [ ] T-29 Ejecutar y documentar la validación manual
      Archivos: `specs/012-ingresar-organizador/validacion.md`
      Escenarios: 1–9
      Depende de: T-26, T-28
      Estimación: 1 h
      Responsable: `SotoCarlos12`
      Nota: sigue la «Validación prevista» del plan. Escenario 7 con dos borradores, a las 17:59 y a las 18:00 del reloj controlable. Escenarios 4–6 en cada ruta protegida, sin cookie y con una cookie alterada, comprobando en PostgreSQL que el evento sigue en «borrador» y que la hora no cambió. Escenario 8 después de `POST /salida`. Escenario 9 con la cartelera, la reserva y el pago sin sesión.
