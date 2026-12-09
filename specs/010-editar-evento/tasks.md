# Tareas: 010 Editar evento en borrador

Base: [especificación](spec.md) y [plan aprobado](plan.md). Todas las tareas son de la iteración 2. `yahirandresd` coordina y desarrolla T-01, T-03 a T-17 y T-19 (3,4 h); `SotoCarlos12` desarrolla T-02 y T-18 (0,85 h). Suman 4,25 h, frente a las 3 h estimadas para CU-10 en el issue #11: la diferencia son las tareas que comparten con el registro (CU-01) las validaciones del evento, la lectura de fecha y hora, y la lectura de las filas de localidades, como pide el plan, para no duplicarlas.

**Dependencias externas.** T-15 y T-16 esperan la sesión y la lista de borradores de CU-12 (`SesionOrganizador` en su T-18, `ConsultarBorradores` en su T-10 y T-12, y la lista en su T-21). Lo demás se puede hacer ya.

**Integración conjunta.** T-07 agrega el método abstracto `actualizar` a `RepositorioEventos`, que la aplicación ya usa. Si se integrara solo, `RepositorioEventosPostgresql` quedaría incompleto y la aplicación fallaría al crearlo. Por eso T-07 y T-11 van en el mismo PR, con un commit por tarea, y antes de unirlo se comprueba que la aplicación arranca.

**Regresión de CU-01.** T-02, T-09 y T-13 cambian piezas del registro. Después de cada una se registra un evento y se comprueba que los mensajes de rechazo del registro siguen iguales.

Algunas tareas cambian archivos que también cambian CU-09 y CU-12 (`evento.py`, `repositorio_eventos.py`, `repositorio_eventos_postgresql.py`, `publicacion_evento.html` y `main.py`); conviene no tenerlas abiertas a la vez.

## Etapa 1: núcleo

- [x] T-01 Definir el rechazo de la edición
      Archivos: `src/hexagono/errores/error_edicion_evento.py`
      Escenarios: 12–14
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: `ErrorEdicionEvento` con el motivo: el evento no existe, «Solo se puede editar un evento en borrador.» o «Las localidades de un evento publicado no se modifican.».

- [x] T-02 Compartir las reglas del evento entre crear y editar
      Archivos: `src/hexagono/dominio/evento.py`
      Escenarios: 7, 9, 10, 15
      Depende de: ninguna
      Estimación: 0,25 h
      Nota: saca de `Evento.crear` a una operación propia las reglas de al menos una localidad, nombres sin repetir (S-13) e inicio posterior a `ahora` (S-14), con los mismos mensajes de `ErrorRegistroEvento`. `crear` se comporta igual que antes.

- [x] T-03 Editar un evento en borrador
      Archivos: `src/hexagono/dominio/evento.py`
      Escenarios: 1–5, 7, 9, 10, 12, 13, 15
      Depende de: T-01, T-02
      Estimación: 0,25 h
      Nota: `editar(nombre, inicio, lugar, localidades, ahora)`. Si el evento está `publicado` y sus localidades cambian, rechaza con el mensaje de las localidades; en cualquier otro estado distinto de `borrador`, con «Solo se puede editar un evento en borrador.». Luego aplica las reglas de T-02 y reemplaza los datos. Conserva el identificador y el estado `borrador`. Renombrar una localidad es reemplazarla por otra con el nombre nuevo (escenario 4).

- [x] T-04 Definir la solicitud de edición
      Archivos: `src/hexagono/puertos/entrada/solicitud_edicion_evento.py`
      Escenarios: 1–15
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: identificador del evento, nombre, fecha, hora de inicio, lugar y la lista de `DatosLocalidad` de CU-01.

- [x] T-05 Definir el resultado de la edición
      Archivos: `src/hexagono/puertos/entrada/resultado_edicion_evento.py`
      Escenarios: 1–5
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: los datos del evento después de editar y su estado.

- [x] T-06 Definir el puerto EditarEvento
      Archivos: `src/hexagono/puertos/entrada/editar_evento.py`
      Escenarios: 1–15
      Depende de: T-04, T-05
      Estimación: 0,1 h

- [x] T-07 Agregar la actualización al repositorio de eventos
      Archivos: `src/hexagono/puertos/salida/repositorio_eventos.py`
      Escenarios: 1–5, 11
      Depende de: ninguna
      Estimación: 0,1 h
      Nota: `actualizar(evento)` guarda nombre, lugar e inicio y reemplaza todas las localidades, en la transacción actual. Se integra junto con T-11.

- [x] T-08 Compartir la lectura de los datos del evento
      Archivos: `src/hexagono/aplicacion/lectura_datos_evento.py`
      Escenarios: 6
      Depende de: ninguna
      Estimación: 0,25 h
      Nota: revisa los datos obligatorios (nombre, fecha, hora de inicio y lugar) y lee la fecha y la hora con los mismos mensajes que hoy tiene `ServicioRegistrarEvento`.

- [x] T-09 Usar la lectura compartida en el registro
      Archivos: `src/hexagono/aplicacion/servicio_registrar_evento.py`
      Escenarios: 6 (regresión de CU-01)
      Depende de: T-08
      Estimación: 0,1 h
      Nota: reemplaza su revisión propia de datos, fecha y hora por la de T-08, sin cambiar los mensajes.

- [x] T-10 Implementar la edición del evento
      Archivos: `src/hexagono/aplicacion/servicio_editar_evento.py`
      Escenarios: 1–15
      Depende de: T-03, T-06, T-07, T-08
      Estimación: 0,5 h
      Nota: revisa los datos con T-08 y construye las localidades con `Localidad.crear` antes de abrir la transacción (escenarios 6 y 8). Luego abre la `UnidadDeTrabajo`, lee el evento con `obtener_con_bloqueo` (si no existe, rechaza: escenario 14), pide la hora a `Reloj`, llama a `editar`, guarda con `actualizar` y confirma. Ante cualquier rechazo, la unidad de trabajo revierte y nada cambia (escenario 11).

## Etapa 2: infraestructura

- [x] T-11 Actualizar el evento y sus localidades en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`
      Escenarios: 1–5, 11
      Depende de: T-07
      Estimación: 0,25 h
      Nota: `UPDATE` de la fila del evento, borrado de sus localidades e inserción de las nuevas, dentro de la transacción que tiene el bloqueo. Se integra junto con T-07 y se comprueba que la aplicación arranca.

## Etapa 3: web del organizador

- [x] T-12 Compartir la lectura de las filas de localidades
      Archivos: `src/adaptadores/entrada/web/formulario_localidades.py`
      Escenarios: 2–4, 8
      Depende de: ninguna
      Estimación: 0,25 h
      Nota: lleva aquí, desde `registro_evento.py`, la lectura de las filas escritas del formulario y su conversión a `DatosLocalidad`. Las filas vacías no cuentan, igual que en CU-01.

- [x] T-13 Usar la lectura compartida de filas en el registro
      Archivos: `src/adaptadores/entrada/web/registro_evento.py`
      Escenarios: 8 (regresión de CU-01)
      Depende de: T-12
      Estimación: 0,1 h

- [x] T-14 Crear la pantalla de edición
      Archivos: `src/adaptadores/entrada/web/plantillas/edicion_evento.html`
      Escenarios: 1–15
      Depende de: T-05
      Estimación: 0,25 h
      Nota: el mismo formulario de filas de localidades del registro, lleno con los datos actuales, con la plantilla base. Muestra el resultado o el rechazo y conserva lo que escribió el organizador. Si el evento no está disponible, muestra «El evento no está disponible para editar» sin formulario.

- [x] T-15 Conectar la edición con sesión
      Archivos: `src/adaptadores/entrada/web/edicion_evento.py`
      Escenarios: 1–16
      Depende de: T-06, T-12, T-14, `SesionOrganizador` y `ConsultarBorradores` de CU-12
      Estimación: 0,5 h
      Nota: seguridad. `GET` y `POST /edicion-evento` exigen sesión: sin ella responden `303` a `GET /ingreso` y no llaman al caso de uso (escenario 16). El `GET` busca el borrador con `ConsultarBorradores`; si no aparece, muestra el mensaje de indisponibilidad. El `POST` arma `SolicitudEdicionEvento` y llama a `EditarEvento`, que da el motivo de los escenarios 12–14.

- [x] T-16 Enlazar la edición desde la lista de borradores
      Archivos: `src/adaptadores/entrada/web/plantillas/publicacion_evento.html`
      Escenarios: 1
      Depende de: T-15, la lista de borradores de CU-12 (T-21 de sus tareas)
      Estimación: 0,1 h
      Nota: un enlace «Editar» en cada borrador.

## Etapa 4: composición

- [x] T-17 Componer la edición
      Archivos: `src/main.py`
      Escenarios: 1–16
      Depende de: T-10, T-11, T-15
      Estimación: 0,25 h
      Nota: arma `ServicioEditarEvento` con la unidad de trabajo y `Reloj`, y monta la ruta con `SesionOrganizador`.

## Etapa 5: validación

- [x] T-18 Ejecutar y documentar la validación manual
      Archivos: `specs/010-editar-evento/validacion.md`
      Escenarios: 1–16
      Depende de: T-09, T-13, T-16, T-17
      Estimación: 0,6 h
      Responsable: `SotoCarlos12`
      Nota: sigue la «Validación prevista» del plan: reloj controlable en 2026-12-10 10:00, un borrador por escenario, y en PostgreSQL la fila del evento y sus localidades antes y después. Escenarios 5 y 15 con el reloj en 2026-12-21 09:00. Escenario 16 sin cookie y con una cookie alterada. Incluye la regresión del registro (CU-01).

- [ ] T-19 Cerrar el escenario pendiente de CU-02
      Archivos: `specs/002-publicar-evento/validacion.md`
      Escenarios: 12 (escenario 2 de CU-02)
      Depende de: T-18
      Estimación: 0,1 h
      Nota: el escenario 2 de CU-02 («las localidades no se modifican después de publicar») quedó pendiente hasta CU-10. Se cambia su fila a «Cumple» con el enlace a la evidencia del escenario 12 de `validacion.md` de CU-10.
