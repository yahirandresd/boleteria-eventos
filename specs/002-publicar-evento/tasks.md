# Tareas: 002 Publicar evento

Las referencias con prefijo CU-04, CU-01 o CU-03 indican tareas del [caso de reserva](../004-reservar-boletas/tasks.md), del [caso de registro](../001-registrar-evento/tasks.md) y del [caso de cartelera](../003-consultar-cartelera/tasks.md). CU-02 no vuelve a crear las piezas de CU-04: lo que les agrega va en tareas propias, que dependen de la tarea de CU-04 que crea cada pieza. Las tareas siguen las cuatro etapas del [plan](plan.md#dependencias-por-etapa).

Todas las tareas son de la iteración 1 y su responsable es `yahirandresd`. Suman 3,75 h, frente a las 3 h estimadas para CU-02 en el acta de planeación.

El escenario 2 (las localidades no se modifican después de publicar) no tiene tarea de código en la iteración 1: según el plan, la regla llega a `Evento` con CU-10 en la iteración 2, junto con `EditarEvento`. La tarea de validación lo anota como pendiente.

Algunas tareas cambian archivos que también cambian tareas de CU-01 y CU-03: `evento.py` (CU-01 T-03), `repositorio_eventos.py` (CU-01 T-04, CU-03 T-05), `repositorio_eventos_postgresql.py` (CU-01 T-11, CU-03 T-08), `registro_evento.html` (CU-01 T-12) y `main.py` (CU-01 T-14, CU-03 T-13). Salvo el botón del registro, no dependen entre sí, pero conviene no tenerlas abiertas a la vez para evitar conflictos.

## Etapa 1: núcleo

- [x] T-01 Definir el rechazo de la publicación de un evento
      Archivos: `src/hexagono/errores/error_publicacion_evento.py`
      Escenarios: 3–6
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: indica el motivo: ya publicado, cancelado, ya llegó la hora de inicio o no existe.

- [x] T-02 Publicar el evento en borrador antes de su hora de inicio
      Archivos: `src/hexagono/dominio/evento.py`
      Escenarios: 1, 3–5
      Depende de: T-01, CU-04 T-01, CU-04 T-03
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: recibe la hora actual como dato. El estado se revisa antes que la hora. No agrega la regla de las localidades de un evento publicado (CU-10, iteración 2).

- [x] T-03 Agregar la operación para guardar el estado de un evento al puerto de eventos
      Archivos: `src/hexagono/puertos/salida/repositorio_eventos.py`
      Escenarios: 1, 6
      Depende de: CU-04 T-14
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: si la lectura con bloqueo de CU-04 T-14 no indica que el evento no existe, esta tarea lo agrega.

- [x] T-04 Definir el DTO de solicitud de publicación
      Archivos: `src/hexagono/puertos/entrada/solicitud_publicacion_evento.py`
      Escenarios: 1, 3–6
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-05 Definir el DTO de resultado de la publicación
      Archivos: `src/hexagono/puertos/entrada/resultado_publicacion_evento.py`
      Escenarios: 1
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-06 Definir el puerto de entrada PublicarEvento
      Archivos: `src/hexagono/puertos/entrada/publicar_evento.py`
      Escenarios: 1, 3–6
      Depende de: T-04, T-05
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-07 Orquestar la publicación con el evento bloqueado y la hora del reloj en una transacción
      Archivos: `src/hexagono/aplicacion/servicio_publicar_evento.py`
      Escenarios: 1, 3–6
      Depende de: T-01, T-02, T-03, T-06, CU-04 T-16, CU-04 T-18
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: lee el evento con bloqueo de su fila (ADR-005). Si hay un rechazo, no guarda nada y la unidad de trabajo revierte.

## Etapa 2: persistencia

- [x] T-08 Guardar el estado del evento en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`
      Escenarios: 1, 6
      Depende de: T-03, CU-04 T-22
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: actualiza solo la columna de estado, dentro de la transacción que tiene el bloqueo; no toca las localidades. Sin cambios en el esquema.

## Etapa 3: web y composición

- [x] T-09 Crear la plantilla del resultado y del rechazo de la publicación
      Archivos: `src/adaptadores/entrada/web/plantillas/publicacion_evento.html`
      Escenarios: 1, 3–6
      Depende de: T-05
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-10 Conectar la ruta de publicación al caso de uso y presentar sus rechazos
      Archivos: `src/adaptadores/entrada/web/publicacion_evento.py`
      Escenarios: 1, 3–6
      Depende de: T-01, T-06, T-09
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: la ruta no exige sesión en la iteración 1 (DT-08).

- [ ] T-11 Agregar el botón «Publicar» al resultado del registro
      Archivos: `src/adaptadores/entrada/web/plantillas/registro_evento.html`
      Escenarios: 1, 3, 5
      Depende de: T-10, CU-01 T-12
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-12 Componer el servicio de publicación y la ruta del organizador
      Archivos: `src/main.py`
      Escenarios: 1, 3–6
      Depende de: T-07, T-08, T-10, CU-04 T-24, CU-04 T-27, CU-04 T-34, CU-04 T-35
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Iteración: 1

## Etapa 4: validación

- [ ] T-13 Ejecutar y documentar la validación manual de CU-02
      Archivos: `specs/002-publicar-evento/validacion.md`
      Escenarios: 1–6
      Depende de: T-11, T-12, CU-01 T-14, CU-03 T-13, CU-04 T-28, CU-04 T-30, CU-04 T-33
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: el reloj controlable se ubica en 2026-12-10 10:00 y, para el escenario 5, en 2026-12-20 19:00. CU-01 T-14 crea el evento en borrador, CU-04 T-30 aporta el evento cancelado, CU-03 T-13 comprueba la cartelera y CU-04 T-35 (incluida en T-12) que se puede reservar. El escenario 2 se anota como pendiente hasta CU-10, en la iteración 2.
