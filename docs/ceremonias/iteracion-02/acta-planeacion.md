# Propuesta de planeación · Iteración 2

Periodo del hito · 5 al 11 de diciembre de 2026.

## Alcance y reparto estimado

El responsable del caso coordina su especificación, plan e integración. El reparto propuesto indica quién prepara cada parte. Las horas de las columnas distribuyen la estimación de cada caso entre los integrantes.

| Caso | Responsable del caso | Yahir | Jesús | Carlos | Total |
|---|---|---:|---:|---:|---:|
| [CU-06 · Procesar resultado del pago](https://github.com/yahirandresd/boleteria-eventos/issues/7) | Jesús | — | 12 h | — | 12 h |
| [CU-07 · Emitir y entregar boletas](https://github.com/yahirandresd/boleteria-eventos/issues/8) | Yahir | 4 h | — | 8 h | 12 h |
| [CU-09 · Cancelar evento](https://github.com/yahirandresd/boleteria-eventos/issues/10) | Yahir | 4 h | 4 h | 4 h | 12 h |
| [CU-10 · Editar evento en borrador](https://github.com/yahirandresd/boleteria-eventos/issues/11) | Yahir | 3 h | — | — | 3 h |
| [CU-11 · Consultar estado de la reserva](https://github.com/yahirandresd/boleteria-eventos/issues/12) | Carlos | — | — | 4 h | 4 h |
| [CU-12 · Ingresar como organizador](https://github.com/yahirandresd/boleteria-eventos/issues/13) | Yahir | 2,5 h | 0,5 h | 1 h | 4 h |
| **Estimación por integrante** | | **13,5 h** | **16,5 h** | **17 h** | **47 h** |

- **CU-07.** Yahir coordina el caso e integra los componentes de códigos, QR y mensajería. Carlos prepara el servicio de emisión.
- **CU-09.** Yahir coordina el caso y el cambio de estado del evento desde la pantalla del organizador. Jesús se encarga de los reembolsos. Carlos se encarga de los avisos.
- **CU-12.** Yahir prepara la especificación y el plan y, tras la revisión, implementa el ingreso y la sesión. Jesús revisa el plan frente a la arquitectura. Carlos ejecuta y documenta la validación, que revisa otro integrante.
- **CU-06, CU-10 y CU-11.** Jesús, Yahir y Carlos, respectivamente, coordinan el trabajo de su caso.

Las 47 h se concilian con las estimaciones vigentes de los seis casos. Esta cifra actualiza el total preliminar de 58 h mencionado en la [propuesta de CU-12](https://github.com/yahirandresd/boleteria-eventos/issues/13#issuecomment-7425103122), cuya diferencia de 11 h quedó sin desglose. La mejora general de estilos queda pendiente de alcance y estimación. Las 9,75 h de las vistas y secuencias se registran en el [hito de la Iteración 0](https://github.com/yahirandresd/boleteria-eventos/milestone/3).

## Prioridad y seguimiento

1. Avanzar las especificaciones y planes de CU-06, CU-07 y CU-12. CU-06 y CU-07 parten de Pago (CU-05). CU-12 atiende el acceso de las pantallas del organizador.
2. Detallar CU-09 con el contrato de emisión de CU-07 y el flujo de pago. Coordinar CU-11 con los contratos que necesita para consultar resultados de pago y mostrar boletas emitidas.
3. Desglosar cada plan aprobado en `tasks.md`. Crear los sub-issues de hasta 4 h y registrar responsable e iteración. Para calcular la carga, usar las estimaciones del desglose en lugar de sumar las mismas horas del issue padre.

El campo **Reparto estimado (h)** del tablero presenta la distribución propuesta. Queda pendiente el visto bueno del equipo y la confirmación de su capacidad para el periodo.
