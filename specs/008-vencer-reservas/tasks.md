# Tareas: 008 Vencer reservas

Las dependencias con prefijo CU-03 y CU-04 remiten a las tareas de [Cartelera](../003-consultar-cartelera/tasks.md) y [Reserva](../004-reservar-boletas/tasks.md).

- [x] T-01 Definir el puerto de entrada VencerReservas
      Archivos: `src/hexagono/puertos/entrada/vencer_reservas.py`
      Escenarios: 1–3
      Depende de: ninguna

- [x] T-02 Agregar la operación de vencimiento al puerto RepositorioReservas
      Archivos: `src/hexagono/puertos/salida/repositorio_reservas.py`
      Escenarios: 1–3
      Depende de: CU-04 T-15, CU-03 T-06

- [x] T-03 Orquestar el vencimiento con el reloj y la unidad de trabajo
      Archivos: `src/hexagono/aplicacion/servicio_vencer_reservas.py`
      Escenarios: 1–3
      Depende de: T-01, T-02, CU-04 T-16, CU-04 T-18

- [ ] T-04 Actualizar en PostgreSQL solo las reservas aún vigentes que alcanzaron su vencimiento
      Archivos: `src/adaptadores/salida/persistencia/repositorio_reservas_postgresql.py`
      Escenarios: 1–3
      Depende de: T-02, CU-04 T-23, CU-03 T-09

- [x] T-05 Invocar VencerReservas desde el adaptador periódico
      Archivos: `src/adaptadores/entrada/periodico/vencer_reservas.py`
      Escenarios: 1–3
      Depende de: T-01

- [ ] T-06 Conectar el vencimiento periódico al repositorio y al reloj configurado
      Archivos: `src/main.py`
      Escenarios: 1–4
      Depende de: T-03, T-04, T-05, CU-04 T-24, CU-03 T-13

- [ ] T-07 Ejecutar y documentar la validación manual de CU-08
      Archivos: `specs/008-vencer-reservas/validacion.md`
      Escenarios: 1–4
      Depende de: T-06, CU-04 T-30 y disponibilidad de datos para una reserva pagada y otra con pago pendiente
