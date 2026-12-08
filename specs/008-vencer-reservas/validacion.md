# Validación de CU-08 · Vencer reservas

- Fecha de ejecución en Colombia · 4 de diciembre de 2026.
- Código verificado · `a86927f`.
- Entorno · Windows, Python 3.12.16, FastAPI servido por Uvicorn y una instancia temporal de PostgreSQL 18.4.
- Resultado · Cumplieron los cuatro escenarios de [spec.md](spec.md).

## Preparación

Se aplicó el esquema de `src/datos/esquema.sql` a una base vacía. Se prepararon tres eventos publicados con inicio el 20 de diciembre de 2026 a las 19:00, cada uno con una localidad General de aforo 10. En cada evento se cargó una reserva de dos boletas creada a las 10:00 del 10 de diciembre y con vencimiento a las 10:10. La primera quedó vigente sin pago, la segunda vigente con un pago pendiente y la tercera pagada con un pago aprobado a las 10:05. Los pagos se insertaron como datos de prueba para reproducir las precondiciones de la especificación.

Se inició la aplicación con `RelojControlable` y se hicieron las consultas HTTP a Cartelera y a la pantalla de demostración. Después de cada avance relevante se consultaron los estados en PostgreSQL. Las horas corresponden a Colombia.

## Resultados observados

| Escenario | Acción | Resultado observado |
|---|---|---|
| 1. Vencimiento sin pago | Consulté el cupo a las 10:09:59, adelanté el reloj a las 10:10:00 y esperé la pasada periódica. | A las 10:09:59 la reserva seguía vigente y había 8 cupos. A las 10:10:00 la consulta mostró 10. Después de la pasada, PostgreSQL mostró la reserva como `vencida`. |
| 2. Vencimiento con pago pendiente | Consulté el evento con una reserva vigente y un pago pendiente. Adelanté el reloj a las 10:10 y consulté los dos estados después de la pasada. | El cupo volvió a 10. PostgreSQL registró la reserva como `vencida` y el pago conservó el estado `pendiente`. |
| 3. Reserva pagada | A las 10:11 esperé una pasada que venciera una reserva testigo en el primer evento, y luego consulté la reserva pagada en su evento. | La reserva pagada conservó su estado, su pago siguió aprobado y la localidad mantuvo 8 cupos. |
| 4. Demostración con reloj controlable | Partí de las 10:00 con 8 cupos, comprobé el segundo anterior al vencimiento y adelanté el reloj a las 10:10. Volví a consultar Cartelera. | El cupo volvió a 10. Las operaciones HTTP locales desde el primer avance hasta la consulta final tomaron 0,147 s, con cero archivos de código modificados. |
