# ADR-008: Calcular la vigencia con el puerto Reloj

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

El tiempo es un puerto (RT-03). Las reservas vencen a los 10 minutos y la venta cierra al inicio del evento (EAC-05, PA-05, CU-08).

## Alternativas consideradas

- **A) Tarea programada que marca vencidas.** Entre dos ejecuciones el cupo queda mal calculado.
- **B) Calcular la vigencia en cada operación.** Siempre exacto; el estado guardado puede quedar atrasado.
- **C) B más una actualización periódica.** Exacto y con el estado guardado al día.

## Decisión

Se elige la opción C. Una reserva cuenta como vigente solo si `Reloj.ahora()` es anterior a su vencimiento, y el cupo se calcula así. El caso de uso `VencerReservas` guarda el estado vencida; lo ejecuta un adaptador de entrada periódico.

`RelojControlable` se puede adelantar desde una pantalla de demostración que solo existe cuando ese reloj está configurado. Los tiempos se manejan en la hora de Colombia (S-08).

## Consecuencias

### Positivas

- El cupo es correcto aunque la tarea periódica no haya corrido.

### Negativas y costos aceptados

- El reloj controlable vive en memoria y vuelve a empezar al reiniciar.

### Riesgos asumidos

- Leer la hora del sistema en el núcleo o en SQL. Mitigación: lista de verificación.

### Vistas que modifica

[Lógica](../vistas/01-logica.md) y [Desarrollo](../vistas/03-desarrollo.md).
