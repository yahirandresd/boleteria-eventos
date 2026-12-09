# Guion de retrospectiva · Iteración 2

**Estado:** preparación para la reunión. Se completará después de la revisión de la iteración con las observaciones de los tres integrantes y los acuerdos que adopten.

## Evidencia al corte del 9 de diciembre

- Los seis casos de uso quedaron cerrados. Cada caso tiene `spec.md`, `plan.md`, `tasks.md` y `validacion.md` en `main`. Los seis desgloses suman 124 tareas completadas. El tablero cuenta 128 de 128 al incluir los cuatro trabajos complementarios. [Tablero de la iteración](https://github.com/users/yahirandresd/projects/1)
- La propuesta partió de 49 h y el desglose del tablero quedó en 52,85 h. Los tres integrantes reportaron 54,50 h en total, una diferencia de 1,65 h frente al desglose. El total es aproximado y ya está incorporado al acta de cierre. [Acta de planeación](acta-planeacion.md) · [Registro de horas](registro-horas-reales.md) · [Acta de cierre](acta-cierre.md#esfuerzo-y-seguimiento)
- La comprobación de CU-11 después de cancelar una reserva pagada dependía de que CU-09 montara su ruta en la aplicación. La prueba se repitió con el montaje integrado. La validación compartida de CU-09 reunió los escenarios de los tres integrantes. [Cancelación #535](https://github.com/yahirandresd/boleteria-eventos/pull/535) · [Consulta #537](https://github.com/yahirandresd/boleteria-eventos/pull/537) · [Validación de CU-09](../../../specs/009-cancelar-evento/validacion.md)

## Guion de 30 minutos

1. **5 minutos.** Carlos presenta el alcance completado y la diferencia entre las horas estimadas y las reportadas. El equipo comprueba la mejora [#310](https://github.com/yahirandresd/boleteria-eventos/issues/310) siguiendo los pasos de la sección siguiente.
2. **15 minutos.** Yahir, Jesús y Carlos tienen cinco minutos cada uno para indicar qué funcionó, qué dificultó el trabajo y qué ajuste proponen.
3. **10 minutos.** El equipo acuerda las acciones, asigna a cada una un responsable y fija cómo comprobar su cumplimiento.

## Verificación de la mejora #310

1. Abrir un evento publicado desde la cartelera y pulsar **Reservar** en una localidad. Comprobar que el código del evento queda visible, prellenado y de solo lectura.
2. Provocar un rechazo del formulario con una cantidad inválida. Comprobar que se conserva el mismo código de solo lectura. Abrir luego `/reserva` desde el menú y comprobar que el campo se puede editar.
3. Al terminar la retrospectiva, consignar el resultado y enlazar la evidencia en el registro de la reunión. [Criterios de la mejora #310](https://github.com/yahirandresd/boleteria-eventos/issues/310)

**Comprobación previa.** En `main` (`80ff6fe`), con PostgreSQL 18.4 temporal, el formulario abierto desde el detalle mostró el código prellenado de solo lectura. El código se mantuvo tras el rechazo por cantidad inválida. Al abrir `/reserva` directamente, el campo fue editable. Queda registrar la comprobación del equipo durante la retrospectiva.

## Propuestas pendientes de acuerdo

| Tema | Propuesta | Qué falta confirmar |
|---|---|---|
| Demostración | Usar el recorrido del guion integrado y repartir la presentación entre los integrantes en el orden de la demo. [Guion de demostración](guion-demo.md) | Sustentación confirmada para el 10 de diciembre a las 4:00 p. m., hora de Colombia. Falta confirmar el espacio de la demo y quién muestra cada tramo. |
| Validaciones compartidas | Desde el desglose, indicar quién verifica cada escenario, enlazar la tarea que lo bloquea y definir qué evidencia se necesita para darlo por cumplido. Por ejemplo, la consulta de CU-11 tras anular una reserva dependía del montaje de la cancelación de CU-09. | Adoptar o ajustar la práctica durante la retrospectiva y registrar responsable, fecha o hito y evidencia esperada. |
| Reparto de roles | Verificar si el docente ya avaló la distribución de cinco roles entre los tres integrantes y registrar la respuesta. [Roles del equipo](../../equipo/roles.md) | Yahir confirma si ya se recibió la respuesta o lleva la consulta al docente. |

## Registro de la reunión

- Fecha y asistentes · Pendientes de registrar.
- Aprendizajes del equipo · Pendientes de registrar.

| Acción acordada | Responsable | Fecha o hito | Evidencia esperada |
|---|---|---|---|
| Pendiente de acordar | | | |
