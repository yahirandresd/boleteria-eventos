# Borrador de acta de cierre · Iteración 2

La iteración abarca del 5 al 11 de diciembre de 2026. Este borrador recoge el estado al 9 de diciembre de 2026 y la evidencia en `main` hasta `e8ced80`.

## Estado al corte

El tablero registra **128 de 128 tareas de trabajo completadas (100 %)**. El hito registra **134 de 135 issues cerrados (99,3 %)**. Los seis issues padre del alcance están cerrados. El único issue abierto es el [seguimiento diario #543](https://github.com/yahirandresd/boleteria-eventos/issues/543), que sigue hasta el 11 de diciembre. [Hito de la iteración 2](https://github.com/yahirandresd/boleteria-eventos/milestone/2)

## Evidencia integrada

| Entregable | Resultado al corte | Evidencia |
|---|---|---|
| [CU-06 · Procesar resultado del pago](https://github.com/yahirandresd/boleteria-eventos/issues/7) | 7/7 subtareas. Se comprobó el resultado de los pagos, la repetición de confirmaciones y los reembolsos con la emisión conectada. | [Validación manual](../../../specs/006-procesar-resultado-pago/validacion.md#ejecución-final-con-cu-07-conectado) |
| [CU-07 · Emitir y entregar boletas](https://github.com/yahirandresd/boleteria-eventos/issues/8) | 35/35 subtareas. Evidencia de los 14 escenarios, incluido el cotejo de QR y la recuperación de emisiones. | [Validación manual](../../../specs/007-emitir-entregar-boletas/validacion.md#registro-de-ejecución) · [PR #542](https://github.com/yahirandresd/boleteria-eventos/pull/542) |
| [CU-09 · Cancelar evento](https://github.com/yahirandresd/boleteria-eventos/issues/10) | 24/24 subtareas. Cumplen los 14 escenarios de cancelación, reembolsos y avisos. | [Validación manual](../../../specs/009-cancelar-evento/validacion.md) |
| [CU-10 · Editar evento en borrador](https://github.com/yahirandresd/boleteria-eventos/issues/11) | 19/19 subtareas. Se repitieron los 16 escenarios en `main` y se cerró el escenario pendiente de publicación de CU-02. | [Validación manual](../../../specs/010-editar-evento/validacion.md#confirmación-en-main) · [PR #539](https://github.com/yahirandresd/boleteria-eventos/pull/539) |
| [CU-11 · Consultar estado de la reserva](https://github.com/yahirandresd/boleteria-eventos/issues/12) | 10/10 subtareas. Cumplen los 11 escenarios, incluida la consulta después de cancelar el evento. | [Validación manual](../../../specs/011-consultar-estado-reserva/validacion.md) · [PR #537](https://github.com/yahirandresd/boleteria-eventos/pull/537) |
| [CU-12 · Ingresar como organizador](https://github.com/yahirandresd/boleteria-eventos/issues/13) | 29/29 subtareas. Cumplen los nueve escenarios de ingreso, protección de rutas, vencimiento, salida y compra sin sesión. | [Validación manual](../../../specs/012-ingresar-organizador/validacion.md) |
| [Estilos de las pantallas existentes](https://github.com/yahirandresd/boleteria-eventos/issues/303) | Se extendieron la plantilla base y el CSS propio para atender la observación de la demo anterior. | [PR #306](https://github.com/yahirandresd/boleteria-eventos/pull/306) |

Los seis casos suman 124 subtareas. Las otras cuatro fueron los estilos, dos ajustes de reserva ([#308](https://github.com/yahirandresd/boleteria-eventos/issues/308) y [#310](https://github.com/yahirandresd/boleteria-eventos/issues/310)) y el consecutivo de intentos de pago ([#346](https://github.com/yahirandresd/boleteria-eventos/issues/346)). La corrección posterior del guion de CU-07 se integró en el [PR #545](https://github.com/yahirandresd/boleteria-eventos/pull/545). El bloque del escenario 01a se ejecutó con PostgreSQL 18.7 y guardó `numero_intento = 1`.

## Revisión y demostración

- La fecha, la hora y la asistencia quedan pendientes de registrar en la revisión.
- El recorrido previsto abarca ingreso, edición, publicación, compra, consulta con QR y cancelación con reembolso. [Guion de la demo](guion-demo.md)
- Después de la revisión se registrarán los pasos que se mostraron en vivo, las observaciones del docente y los acuerdos.

## Esfuerzo y seguimiento

La [propuesta de planeación](acta-planeacion.md) partió de 49 h estimadas y el desglose del tablero quedó en 52,85 h. Los tres integrantes confirmaron sus horas reales el 9 de diciembre de 2026 en el [registro de horas](registro-horas-reales.md) ([PR #547](https://github.com/yahirandresd/boleteria-eventos/pull/547)).

| Integrante | Propuesta | Desglose del tablero | Horas reales | Diferencia con el desglose |
|---|---:|---:|---:|---:|
| Yahir Rangel | 15,5 h | 17,70 h | 16,50 h aproximadas | −1,20 h |
| Jesús Milian | 16,5 h | 17,50 h | 20 h aproximadas | +2,50 h |
| Carlos Soto | 17 h | 17,65 h | 18 h | +0,35 h |
| **Equipo** | **49 h** | **52,85 h** | **54,50 h aproximadas** | **+1,65 h** |

El equipo dedicó 1,65 h más que el desglose (3,1 %) y 5,50 h más que la propuesta (11,2 %). El total es aproximado porque las horas de Yahir y Jesús se reconstruyeron al final de la iteración.

Completar el último seguimiento del equipo el 11 de diciembre y registrar el cierre del [#543](https://github.com/yahirandresd/boleteria-eventos/issues/543).

## Retrospectiva

**Pendiente.** Se diligencia después de la revisión con la participación de los tres integrantes. Quedan por registrar los aprendizajes, las acciones acordadas y sus responsables. [Normas del equipo](../../equipo/normas.md#2-reuniones)
