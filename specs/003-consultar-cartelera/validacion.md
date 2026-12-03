# Validación manual de CU-03 · Consultar cartelera

- Fecha de ejecución en Colombia · 2 de diciembre de 2026.
- Código verificado · `98d512e`.
- Entorno · Windows, Python 3.12.16, FastAPI servido por Uvicorn y PostgreSQL 18.4 en una instancia temporal.
- Resultado · Los siete escenarios de [spec.md](spec.md) cumplieron, incluidas las dos variantes del escenario 6.

## Preparación

Aplicar `src/datos/esquema.sql` en una base de demostración y ejecutar `src/datos/cargar_demostracion.py`. Configurar `DATABASE_URL` con esa base, `SIA` con `SiaSimulado` y `RELOJ` con `RelojControlable`. Arrancar la aplicación con `uvicorn main:app --app-dir src` y adelantar el reloj desde `/demostracion/reloj` hasta el 10 de diciembre de 2026 a las 10:00, hora de Colombia.

Usar `demo-concierto` como evento publicado. Preparar los estados y cantidades de cada fila en la base temporal. Para los escenarios 2 y 3, repartir las boletas en reservas de hasta cuatro y dejar las vigentes con vencimiento posterior a la hora de consulta. Restablecer las reservas de `demo-concierto` antes del escenario 4. Después de comprobar la cartelera vacía, volver a publicar `demo-concierto` para el escenario 7.

## Resultados observados

| Escenario | Acción y datos | Resultado observado |
|---|---|---|
| 1. Solo eventos publicados | Consulté `/cartelera` con el concierto publicado, «Obra en preparación» en borrador y «Conferencia suspendida» cancelada. | HTTP 200. Apareció «Concierto de fin de año», con fecha 2026-12-20, inicio a las 19:00 y lugar «Teatro universitario». Se omitieron el borrador y el cancelado. |
| 2. Detalle y cupo | Consulté `/cartelera/demo-concierto` con 30 boletas pagadas y 5 vigentes en General. | HTTP 200. General mostró el precio de 40.000 pesos y 65 cupos. |
| 3. Localidad agotada | Consulté el detalle con 98 boletas pagadas y 2 vigentes en General. | HTTP 200. General mostró 0 cupos. |
| 4. Vencimiento al adelantar el reloj | Reservé 4 boletas de General a las 10:00 y confirmé un cupo de 96. Envié el avance del reloj a las 10:10 y volví a consultar el detalle. | El cupo pasó de 96 a 100 en el instante límite. Desde el envío del avance hasta recibir el detalle transcurrieron 0,032 s en la comprobación HTTP local, con cero archivos de código modificados. |
| 5. Cartelera vacía | Pasé los eventos publicados de la base temporal a borrador y consulté `/cartelera`. | HTTP 200. Se mostró «No hay eventos disponibles». |
| 6. Evento no disponible | Consulté directamente `/cartelera/demo-borrador` y `/cartelera/demo-cancelado`. | HTTP 404 en ambos casos. Se mostró «Evento no disponible» y se omitieron las localidades. |
| 7. Venta cerrada al inicio | Restauré el concierto a publicado, adelanté el reloj al 20 de diciembre a las 19:00 y consulté el listado y el detalle. | HTTP 200 en ambas consultas. El concierto siguió visible con «Venta cerrada» y sin opción de reservar. Un intento directo de reservar devolvió HTTP 400. |
