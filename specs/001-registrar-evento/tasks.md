# Tareas: 001 Registrar evento

Las referencias con prefijo CU-04 o CU-03 indican tareas del [caso de reserva](../004-reservar-boletas/tasks.md) y del [caso de cartelera](../003-consultar-cartelera/tasks.md). CU-01 no vuelve a crear las piezas de CU-04: lo que les agrega va en tareas propias, que dependen de la tarea de CU-04 que crea cada pieza. Las tareas siguen las cuatro etapas del [plan](plan.md#dependencias-por-etapa).

Todas las tareas son de la iteración 1 y su responsable es `yahirandresd`. Suman 5,25 h, frente a las 5 h estimadas para CU-01 en el acta de planeación.

Algunas tareas cambian archivos que también cambian tareas de CU-03: `localidad.py` (CU-03 T-01), `repositorio_eventos.py` (CU-03 T-05), `repositorio_eventos_postgresql.py` (CU-03 T-08) y `main.py` (CU-03 T-13). No dependen entre sí, pero conviene no tenerlas abiertas a la vez para evitar conflictos.

## Etapa 1: núcleo

- [x] T-01 Definir el rechazo del registro de un evento
      Archivos: `src/hexagono/errores/error_registro_evento.py`
      Escenarios: 3–7
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-02 Exigir aforo de al menos 1 y precio de al menos 1 peso en la localidad
      Archivos: `src/hexagono/dominio/localidad.py`
      Escenarios: 1, 2, 5
      Depende de: T-01, CU-04 T-02
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-03 Crear el evento en borrador con al menos una localidad, sin nombres repetidos e inicio futuro
      Archivos: `src/hexagono/dominio/evento.py`
      Escenarios: 1, 2, 4, 6, 7
      Depende de: T-01, T-02, CU-04 T-01, CU-04 T-03
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-04 Agregar la operación para guardar un evento nuevo al puerto de eventos
      Archivos: `src/hexagono/puertos/salida/repositorio_eventos.py`
      Escenarios: 1, 2
      Depende de: CU-04 T-14
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-05 Definir el DTO de una localidad
      Archivos: `src/hexagono/puertos/entrada/datos_localidad.py`
      Escenarios: 1, 2, 4, 5, 6
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-06 Definir el DTO de solicitud de registro
      Archivos: `src/hexagono/puertos/entrada/solicitud_registro_evento.py`
      Escenarios: 1–7
      Depende de: T-05
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-07 Definir el DTO de resultado del registro
      Archivos: `src/hexagono/puertos/entrada/resultado_registro_evento.py`
      Escenarios: 1, 2
      Depende de: T-05
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-08 Definir el puerto de entrada RegistrarEvento
      Archivos: `src/hexagono/puertos/entrada/registrar_evento.py`
      Escenarios: 1–7
      Depende de: T-06, T-07
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-09 Orquestar el registro: datos obligatorios, hora, identificador y guardado en una transacción
      Archivos: `src/hexagono/aplicacion/servicio_registrar_evento.py`
      Escenarios: 1–7
      Depende de: T-01, T-03, T-04, T-08, CU-04 T-16, CU-04 T-18, CU-04 T-19
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: si CU-04 T-02 le da a la localidad un identificador propio, también se pide a `GeneradorCodigos`.

## Etapa 2: persistencia y adaptadores

- [x] T-10 Completar el esquema con nombre y lugar del evento y nombre de localidad único por evento
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1, 2, 6
      Depende de: CU-04 T-21
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: si el esquema ya estaba aplicado, la base se recrea (DT-06).

- [ ] T-11 Guardar el evento y sus localidades en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`
      Escenarios: 1, 2
      Depende de: T-04, T-10, CU-04 T-22
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1

## Etapa 3: web y composición

- [ ] T-12 Crear la plantilla del formulario con varias localidades y del resultado del registro
      Archivos: `src/adaptadores/entrada/web/plantillas/registro_evento.html`
      Escenarios: 1–7
      Depende de: T-07
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-13 Conectar el formulario al caso de uso y presentar sus rechazos
      Archivos: `src/adaptadores/entrada/web/registro_evento.py`
      Escenarios: 1–7
      Depende de: T-08, T-12
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: un campo vacío llega como dato faltante. La ruta no exige sesión en la iteración 1 (DT-08).

- [ ] T-14 Componer el servicio de registro y la ruta del organizador
      Archivos: `src/main.py`
      Escenarios: 1–7
      Depende de: T-09, T-11, T-13, CU-04 T-24, CU-04 T-27, CU-04 T-29, CU-04 T-34, CU-04 T-35
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

## Etapa 4: validación

- [ ] T-15 Ejecutar y documentar la validación manual de CU-01
      Archivos: `specs/001-registrar-evento/validacion.md`
      Escenarios: 1–7
      Depende de: T-14, CU-04 T-28, CU-04 T-33, CU-03 T-13
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: el reloj controlable se ubica en 2026-12-10 10:00. CU-03 T-13 hace falta para comprobar que el evento no aparece en la cartelera, y CU-04 T-35 (incluida en T-14) para comprobar que no se puede reservar.
