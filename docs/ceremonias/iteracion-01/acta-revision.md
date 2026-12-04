# Borrador de acta de revisión · Iteración 1

Corte del 4 de diciembre de 2026 · Periodo del 28 de noviembre al 4 de diciembre

Este borrador recoge la evidencia disponible para que el equipo complete el acta de revisión. La asistencia, los acuerdos de la sesión y las horas reales quedan por registrar.

## Alcance revisado

| Caso de uso | Evidencia al corte | Estado |
|---|---|---|
| [CU-01 · Registrar evento](https://github.com/yahirandresd/boleteria-eventos/issues/2) | 6 de 15 subtareas cerradas. Los PR [#257](https://github.com/yahirandresd/boleteria-eventos/pull/257) y [#261](https://github.com/yahirandresd/boleteria-eventos/pull/261) ya se integraron y cubren las reglas de localidad y la persistencia del evento. | En curso. |
| [CU-02 · Publicar evento](https://github.com/yahirandresd/boleteria-eventos/issues/3) | 3 de 13 subtareas cerradas. La demostración de Cartelera partió de eventos publicados preparados en la base. | En curso. |
| [CU-03 · Consultar cartelera](https://github.com/yahirandresd/boleteria-eventos/issues/4) | 14 de 14 subtareas cerradas. Los siete escenarios cumplieron en Python 3.12 y PostgreSQL 18. Evidencia integrada en el [PR #225](https://github.com/yahirandresd/boleteria-eventos/pull/225). | Validado. |
| [CU-04 · Reservar boletas](https://github.com/yahirandresd/boleteria-eventos/issues/5) | 36 de 37 subtareas cerradas. La evidencia completa está en el [PR #167](https://github.com/yahirandresd/boleteria-eventos/pull/167), con revisión de la ejecución en Python 3.12 pendiente. | Validación final en revisión. |
| [CU-05 · Pagar reserva](https://github.com/yahirandresd/boleteria-eventos/issues/6) | 21 de 32 subtareas cerradas. Se integró el repositorio de pagos a la unidad de trabajo ([PR #258](https://github.com/yahirandresd/boleteria-eventos/pull/258)). Siguen pendientes la integración de las piezas de pago y la validación del flujo completo. | En curso. |
| [CU-08 · Vencer reservas](https://github.com/yahirandresd/boleteria-eventos/issues/9) | 7 de 7 subtareas cerradas. Los cuatro escenarios cumplieron en Python 3.12 y PostgreSQL 18. Evidencia integrada en el [PR #253](https://github.com/yahirandresd/boleteria-eventos/pull/253). | Validado. |

La evidencia de CU-08 muestra que el cupo se libera al cumplirse los diez minutos, incluso si el pago sigue pendiente, y que una reserva pagada conserva sus cupos. Para probar esos estados se prepararon pagos de ejemplo en PostgreSQL.

## Observación de la demostración

Yahir presentó la demostración ante el docente y reportó que la observación principal fue la presentación visual de las pantallas. La iteración no incluyó tareas de estilos y las pantallas se mostraron sin CSS.

Yahir propuso incorporar una plantilla base y CSS propio para las pantallas existentes en la iteración 2, de acuerdo con ADR-002, ADR-003 y las convenciones del repositorio. Queda pendiente que el equipo acuerde su inclusión en la planeación.

## Estimación y cierre

- La [planeación](acta-planeacion.md) estimó 59 h al inicio. El desglose subió la estimación a 64,5 h, 5,5 h sobre la cifra inicial y 4,5 h sobre la capacidad prevista de 60 h.
- El cálculo de la desviación frente al esfuerzo real queda pendiente del registro de horas de los tres integrantes.
- Las vistas física y de procesos y los diagramas de secuencia quedaron pendientes de integración al corte.
- La etiqueta `v0.1` estaba pendiente al corte.

## Datos por completar durante la revisión

- Asistentes a la revisión y confirmación del seguimiento a la observación del docente.
- Horas reales por integrante y acuerdos sobre los entregables pendientes.
- Conclusiones de equipo para la retrospectiva.
