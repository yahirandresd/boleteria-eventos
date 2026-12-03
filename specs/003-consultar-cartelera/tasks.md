# Tareas: 003 Consultar cartelera

Las referencias con prefijo CU-04 indican tareas del [caso de reserva](../004-reservar-boletas/tasks.md). CU-04 T-20 reutilizará el cálculo de cupo de CU-03 T-01 dentro de su unidad de trabajo. La regla vive en el dominio y ambos servicios pueden llamarla por separado.

- [x] T-01 Calcular el cupo disponible de una localidad
      Archivos: `src/hexagono/dominio/localidad.py`
      Escenarios: 2, 3, 4
      Depende de: CU-04 T-02, CU-04 T-06

- [x] T-02 Definir el DTO de solicitud de cartelera
      Archivos: `src/hexagono/puertos/entrada/solicitud_cartelera.py`
      Escenarios: 1–7
      Depende de: ninguna

- [x] T-03 Definir el DTO de resultado de cartelera
      Archivos: `src/hexagono/puertos/entrada/resultado_cartelera.py`
      Escenarios: 1–7
      Depende de: ninguna

- [x] T-04 Definir el puerto de entrada ConsultarCartelera
      Archivos: `src/hexagono/puertos/entrada/consultar_cartelera.py`
      Escenarios: 1–7
      Depende de: T-02, T-03

- [x] T-05 Agregar las lecturas de listado y detalle al puerto de eventos
      Archivos: `src/hexagono/puertos/salida/repositorio_eventos.py`
      Escenarios: 1–7
      Depende de: CU-04 T-14

- [x] T-06 Agregar la lectura de reservas para el cálculo del cupo
      Archivos: `src/hexagono/puertos/salida/repositorio_reservas.py`
      Escenarios: 2, 3, 4
      Depende de: CU-04 T-15
      Nota: reutiliza `listar_por_evento`, integrado en CU-04 T-15. Devuelve las reservas del evento con los datos que usa el dominio para calcular el cupo.

- [x] T-07 Consultar cartelera y detalle con cupo y cierre de venta
      Archivos: `src/hexagono/aplicacion/servicio_consultar_cartelera.py`
      Escenarios: 1–7
      Depende de: T-01, T-04, T-05, T-06, CU-04 T-03, CU-04 T-18

- [x] T-08 Leer los eventos de cartelera en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`
      Escenarios: 1–7
      Depende de: T-05, CU-04 T-22

- [x] T-09 Leer las reservas necesarias para calcular el cupo en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_reservas_postgresql.py`
      Escenarios: 2, 3, 4
      Depende de: T-06, CU-04 T-23
      Nota: reutiliza `listar_por_evento` de CU-04 T-23. La consulta lee pagadas y vigentes sin bloqueo de escritura. El dominio evalúa el vencimiento con la hora de `Reloj`.

- [x] T-10 Crear la plantilla del listado de cartelera
      Archivos: `src/adaptadores/entrada/web/plantillas/cartelera.html`
      Escenarios: 1, 5, 7
      Depende de: T-03

- [x] T-11 Crear la plantilla del detalle y del evento no disponible
      Archivos: `src/adaptadores/entrada/web/plantillas/detalle_evento.html`
      Escenarios: 2, 3, 4, 6
      Depende de: T-03

- [x] T-12 Conectar las consultas web con el puerto de cartelera
      Archivos: `src/adaptadores/entrada/web/cartelera.py`
      Escenarios: 1–7
      Depende de: T-04, T-10, T-11

- [x] T-13 Componer la cartelera con los repositorios y el reloj configurado
      Archivos: `src/main.py`
      Escenarios: 1–7
      Depende de: T-07, T-08, T-09, T-12, CU-04 T-35

- [x] T-14 Ejecutar y documentar la validación manual de CU-03
      Archivos: `specs/003-consultar-cartelera/validacion.md`
      Escenarios: 1–7
      Depende de: T-13, CU-04 T-30
