# Acta de planeación — Iteración 1

> Propuesta del gerente de planeación, Carlos David Soto Betancourt (`SotoCarlos12`), para revisión y firma del líder. El reparto de roles sigue pendiente de visto bueno del docente (`docs/equipo/roles.md`).

- **Fecha de la planeación:** 2026-11-30
- **Iteración:** 1 (2026-11-28 al 2026-12-04)
- **Participantes propuestos:** Yahir Andres Rangel Dueñas, Jesus David Milian Saza, Carlos David Soto Betancourt
- **Canal de seguimiento diario:** issue de seguimiento de la iteración, antes de las 8:00 p. m., según `docs/equipo/normas.md`.

## 1. Capacidad

Para esta propuesta se usa una capacidad conservadora de **3 integrantes × 20 h = 60 h** para la iteración. Si el docente confirma otro reparto o disponibilidad, se ajusta esta acta antes de la revisión del 4 de diciembre.

El reparto de las 59 h estimadas, verificado en GitHub el 1 de diciembre, combina las estimaciones de CU-01, CU-02, CU-03 y CU-08 con las de los sub-issues de CU-04 y CU-05.

| Integrante | Casos a cargo sin sub-issues | Sub-issues de CU-04 | Sub-issues de CU-05 | Carga estimada | Margen |
|---|---:|---:|---:|---:|---:|
| Carlos (`SotoCarlos12`) | 13 h | 3 h | 3,75 h | 19,75 h | 0,25 h |
| Jesús (`jesucr1st0`) | 0 h | 12 h | 7,50 h | 19,50 h | 0,50 h |
| Yahir (`yahirandresd`) | 8 h | 7 h | 4,75 h | 19,75 h | 0,25 h |
| **Total** | **21 h** | **22 h** | **16 h** | **59 h** | **1 h** |

Queda **1 h de margen total** antes de contar el tiempo de revisión, gestión y preparación de la demostración. El equipo debe confirmar la disponibilidad restante y ajustar el alcance si esas actividades superan el margen.

### Ajuste tras la descomposición (2 de diciembre)

Al escribir los `tasks.md`, las estimaciones de cuatro casos subieron y la iteración pasó de 59 h a **64,5 h**, 4,5 h por encima de la capacidad de 60 h. Las cifras salen de los sub-issues en GitHub y, para CU-05, de `specs/005-pagar-reserva/tasks.md`, verificados el 2 de diciembre.

| Caso | Acta | Con las tareas | Diferencia | Motivo |
|---|---:|---:|---:|---|
| CU-01 | 5 h | 5,25 h | +0,25 h | Descomposición en 15 tareas |
| CU-02 | 3 h | 3,75 h | +0,75 h | Descomposición en 13 tareas |
| CU-04 | 22 h | 22,25 h | +0,25 h | T-37, plantilla del reloj de demostración ([#161](https://github.com/yahirandresd/boleteria-eventos/issues/161)) |
| CU-05 | 16 h | 20,25 h | +4,25 h | T-26 y T-27, adelantadas de CU-06 (2,5 h), y T-28 a T-32, para la reserva pagada y la unidad de trabajo (1,75 h), en el [PR #156](https://github.com/yahirandresd/boleteria-eventos/pull/156) |
| **Total** | **59 h** | **64,5 h** | **+5,5 h** | CU-03 (5 h) y CU-08 (8 h) no cambian |

| Integrante | CU-01, CU-02, CU-03 y CU-08 | CU-04 | CU-05 | Carga estimada | Margen |
|---|---:|---:|---:|---:|---:|
| Carlos (`SotoCarlos12`) | 13 h | 3 h | 3,75 h | 19,75 h | 0,25 h |
| Jesús (`jesucr1st0`) | 0 h | 12,25 h | 10,75 h | 23 h | −3 h |
| Yahir (`yahirandresd`) | 9 h | 7 h | 5,75 h | 21,75 h | −1,75 h |
| **Total** | **22 h** | **22,25 h** | **20,25 h** | **64,5 h** | **−4,5 h** |

**Decisión:** se acepta el exceso y no se pasa alcance a la iteración 2. Jesús y Yahir trabajan por encima de las 20 h supuestas. En la revisión del 4 de diciembre, lo real se compara con estas 64,5 h, y la diferencia con las 59 h planeadas se presenta como desviación de la planeación.

La estimación de un caso de uso puede superar 4 horas. Cada tarea se registró como sub-issue de **≤ 4 h**, con estimación, responsable e iteración.

## 2. Backlog prioritario completo

Fuente: `docs/drivers.md`, secciones 1 y 5. El ID, el caso de uso y la prioridad se mantienen iguales en GitHub.

| Orden | ID | Caso de uso | Prioridad | Estimación | Iteración | Responsable propuesto | Issue | Dependencias |
|---:|---|---|---|---:|---:|---|---:|---|
| 1 | CU-04 | Reservar boletas | P0 alta/alta | 22 h | 1 | `jesucr1st0` | [#5](https://github.com/yahirandresd/boleteria-eventos/issues/5) | CU-01, CU-02, CU-03 |
| 2 | CU-05 | Pagar reserva | P0 alta/alta | 16 h | 1 | `jesucr1st0` | [#6](https://github.com/yahirandresd/boleteria-eventos/issues/6) | CU-04 |
| 3 | CU-06 | Procesar resultado del pago | P0 alta/alta | 12 h | 2 | `jesucr1st0` | [#7](https://github.com/yahirandresd/boleteria-eventos/issues/7) | CU-05 |
| 4 | CU-07 | Emitir y entregar boletas | P0 alta/alta | 12 h | 2 | `yahirandresd` | [#8](https://github.com/yahirandresd/boleteria-eventos/issues/8) | CU-05 |
| 5 | CU-09 | Cancelar evento | P0 alta/alta | 12 h | 2 | `yahirandresd` | [#10](https://github.com/yahirandresd/boleteria-eventos/issues/10) | CU-05, CU-07 |
| 6 | CU-08 | Vencer reservas | P0 alta/alta | 8 h | 1 | `SotoCarlos12` | [#9](https://github.com/yahirandresd/boleteria-eventos/issues/9) | CU-04 |
| 7 | CU-01 | Registrar evento | P1 alta/baja | 5 h | 1 | `yahirandresd` | [#2](https://github.com/yahirandresd/boleteria-eventos/issues/2) | Ninguna |
| 8 | CU-03 | Consultar cartelera | P1 alta/baja | 5 h | 1 | `SotoCarlos12` | [#4](https://github.com/yahirandresd/boleteria-eventos/issues/4) | CU-02 |
| 9 | CU-11 | Consultar estado de la reserva | P2 baja/baja | 4 h | 2 | `SotoCarlos12` | [#12](https://github.com/yahirandresd/boleteria-eventos/issues/12) | CU-04, CU-05 |
| 10 | CU-12 | Ingresar como organizador | P1 alta/baja | 4 h | 2 | `yahirandresd` | [#13](https://github.com/yahirandresd/boleteria-eventos/issues/13) | Ninguna |
| 11 | CU-02 | Publicar evento | P1 alta/baja | 3 h | 1 | `yahirandresd` | [#3](https://github.com/yahirandresd/boleteria-eventos/issues/3) | CU-01 |
| 12 | CU-10 | Editar evento en borrador | P2 baja/baja | 3 h | 2 | `yahirandresd` | [#11](https://github.com/yahirandresd/boleteria-eventos/issues/11) | CU-01 |

> CU-01, CU-02 y CU-03 se ordenan antes de CU-04 por dependencia, aunque su prioridad intrínseca sea P1.

## 3. Selección de la iteración 1

| ID | Estimación | Responsable del caso | Criterios de aceptación |
|---|---:|---|---|
| CU-01 | 5 h | `yahirandresd` | Escenarios de `specs/001-registrar-evento/spec.md` |
| CU-02 | 3 h | `yahirandresd` | Escenarios de `specs/002-publicar-evento/spec.md` |
| CU-03 | 5 h | `SotoCarlos12` | Escenarios de `specs/003-consultar-cartelera/spec.md` |
| CU-04 | 22 h | `jesucr1st0` | Escenarios 1–18 de `specs/004-reservar-boletas/spec.md` |
| CU-05 | 16 h | `jesucr1st0` | Escenarios 1–13 de `specs/005-pagar-reserva/spec.md` |
| CU-08 | 8 h | `SotoCarlos12` | Escenarios de `specs/008-vencer-reservas/spec.md` |
| **Total** | **59 h** | | Dentro de la capacidad de 60 h |

Tras la descomposición, la selección suma 64,5 h, por encima de la capacidad; véase el ajuste de la sección 1.

Quedan para la iteración 2: CU-06, CU-07, CU-09, CU-10, CU-11 y CU-12, con 47 h estimadas.

## 4. Sub-issues creados

| Caso de uso | Tareas | Sub-issues | Horas |
|---|---:|---:|---:|
| CU-04 | `specs/004-reservar-boletas/tasks.md` | 36 | 22 h |
| CU-05 | `specs/005-pagar-reserva/tasks.md` | 25 | 16 h |
| **Total** | | **61** | **38 h** |

Cada sub-issue tiene estimación individual ≤ 4 h, responsable e iteración. La tarjeta del caso de uso correspondiente es su issue padre. Los 25 sub-issues de CU-05 quedan sujetos a la aprobación previa de `specs/005-pagar-reserva/plan.md` por parte del gerente de desarrollo; los sub-issues de CU-01, CU-02, CU-03 y CU-08 se crean al aprobar sus respectivos planes y descomposiciones.

Jesús coordina [CU-04 (#5)](https://github.com/yahirandresd/boleteria-eventos/issues/5) y [CU-05 (#6)](https://github.com/yahirandresd/boleteria-eventos/issues/6). En GitHub se reasignaron 23 sub-issues para distribuir la ejecución:

- Carlos asumió 5 h en #44, #45, #47, #48, #68, #69 y #71. También conserva #73 y #74, que suman 1,75 h de verificación de CU-05.
- Yahir asumió 11,75 h en #34 a #43 y #61 a #66.

## 5. Etiquetas e hitos creados

- Prioridad: `P0-alta-alta`, `P1-alta-baja`, `P2-baja-baja`, `P3-baja-alta` (creada para completar el cuadrante, sin ítems).
- Iteración: `iteracion-1`, `iteracion-2`.
- Tipo: `tarea`, `mejora`.
- Hitos: `Iteración 1` e `Iteración 2`.

## 6. Planeado vs. real

| ID | Planeado | Real al cierre | Desviación | Responsable |
|---|---:|---:|---:|---|
| CU-01 | 5 h | — | — | `yahirandresd` |
| CU-02 | 3 h | — | — | `yahirandresd` |
| CU-03 | 5 h | — | — | `SotoCarlos12` |
| CU-04 | 22 h | — | — | `jesucr1st0` |
| CU-05 | 16 h | — | — | `jesucr1st0` |
| CU-08 | 8 h | — | — | `SotoCarlos12` |

La columna **Real** se completa en la revisión del 4 de diciembre con base en las horas reportadas por los responsables.

## 7. Acuerdos y pendientes de proceso

1. Todo cambio entra por pull request, con revisor distinto del autor y `Closes #N` en la descripción.
2. Un commit por tarea, con formato `T-xx <título> (CU-xx)`.
3. La revisión de PR usa la lista de `docs/equipo/normas.md`, incluida la regla de dependencia del núcleo.
4. Las acciones de la retrospectiva se crean como issues con etiqueta `mejora` y se verifican en la iteración 2.
5. El tablero de GitHub Projects [«Boletería de eventos»](https://github.com/users/yahirandresd/projects/1) se creó el 1 de diciembre. Al 2 de diciembre tiene 101 de los 115 issues del repositorio. **Pendiente:** agregar los 12 que faltan: 11 sub-issues de CU-01 (#136 a #141, #143, #144, #146, #147 y #149) y [#161](https://github.com/yahirandresd/boleteria-eventos/issues/161) de CU-04. Los otros dos, #77 y #78, están cerrados como no planeados.
6. Las normas y las firmas de los tres integrantes se integraron en el [PR #80](https://github.com/yahirandresd/boleteria-eventos/pull/80).
7. **Pendiente:** completar los `spec.md` de CU-06, CU-07 y CU-09 a CU-12 antes de implementarlos. Estado de los demás documentos de la iteración 1, verificado en GitHub el 2 de diciembre:
   - CU-01 y CU-03: plan y tareas integrados. CU-01 en los [PR #82](https://github.com/yahirandresd/boleteria-eventos/pull/82) y [#103](https://github.com/yahirandresd/boleteria-eventos/pull/103); CU-03 en los [PR #81](https://github.com/yahirandresd/boleteria-eventos/pull/81) y [#87](https://github.com/yahirandresd/boleteria-eventos/pull/87).
   - CU-02: plan y tareas integrados en los [PR #108](https://github.com/yahirandresd/boleteria-eventos/pull/108) y [#160](https://github.com/yahirandresd/boleteria-eventos/pull/160).
   - CU-05: plan y tareas aprobados e integrados en los [PR #105](https://github.com/yahirandresd/boleteria-eventos/pull/105) y [#156](https://github.com/yahirandresd/boleteria-eventos/pull/156). El issue [#6](https://github.com/yahirandresd/boleteria-eventos/issues/6) quedó sincronizado con 32 sub-issues que suman 20,25 h.
8. CU-08 ya tiene `spec.md`, `plan.md` y `tasks.md` en `main` ([PR #84](https://github.com/yahirandresd/boleteria-eventos/pull/84), [#102](https://github.com/yahirandresd/boleteria-eventos/pull/102) y [#109](https://github.com/yahirandresd/boleteria-eventos/pull/109)) y sus 7 sub-issues, de [#112](https://github.com/yahirandresd/boleteria-eventos/issues/112) a [#117](https://github.com/yahirandresd/boleteria-eventos/issues/117) y [#119](https://github.com/yahirandresd/boleteria-eventos/issues/119), verificado en GitHub el 2 de diciembre.
9. La descomposición subió la iteración a 64,5 h frente a 60 h de capacidad. Se acepta el exceso sin pasar alcance a la iteración 2 (véase el ajuste de la sección 1).

## Firma

| Rol | Integrante | Estado |
|---|---|---|
| Gerente de planeación | Carlos David Soto Betancourt | Propuesta registrada 2026-11-30 |
| Líder de equipo | Yahir Andres Rangel Dueñas | Aprobada 2026-12-01 |
| Gerente de desarrollo | Jesus David Milian Saza | Aprobada 2026-12-01 |
