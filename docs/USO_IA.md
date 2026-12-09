# Declaración de uso de inteligencia artificial

> Registro inicial. Se actualiza al final de cada iteración con lo que el equipo corrigió a mano.

## Agentes usados

| Integrante | Agente | Uso principal |
|---|---|---|
| `SotoCarlos12` | OpenCode (modelo Big Pickle), Antigravity y Codex (OpenAI) | OpenCode para la planeación inicial, Antigravity para la revisión del proceso y Codex para especificación, planeación, descomposición e implementación. |
| `yahirandresd` | Claude Code (Anthropic) desde la semana 0. Codex (OpenAI) desde el 2026-12-02, solo para revisar PR | Claude Code para la documentación de arquitectura de la semana 0, las especificaciones, los planes y tareas de CU-01 y CU-02, la implementación y el proceso en GitHub. Codex para revisar los PR de los compañeros. |
| `jesucr1st0` | Codex (OpenAI) | Planeación y descomposición, implementación, documentación y revisión, según su [registro de uso de Codex](#uso-de-codex-jesucr1st0). |

- **Fuentes cargadas manualmente:** `AGENTS.md`, `prompts/`, `docs/`, `specs/` y el enunciado del proyecto.

Las secciones «Fases en que se usó», «Revisión humana» y «Correcciones hechas a mano» describen el trabajo de `SotoCarlos12`. El de cada otro integrante va en su propia sección.

## Fases en que se usó

| Fase SDD / proceso | Uso | Salida revisada |
|---|---|---|
| Planeación | Construcción del backlog de 12 casos de uso a partir de `docs/drivers.md`, con prioridad, estimación, iteración y responsable propuesto | Issues #2 a #13 y `docs/ceremonias/iteracion-01/acta-planeacion.md` |
| Fase 2: planear | Generación de `specs/005-pagar-reserva/plan.md` desde `spec.md`, ADR y vista de desarrollo | `plan.md` corregido (sin componentes fuera de vista), pendiente de aprobación del gerente de desarrollo |
| Fase 3: descomponer | Generación preliminar de `specs/005-pagar-reserva/tasks.md` con 25 tareas | Retenido fuera del PR de `plan.md`: se cerrará solo después de aprobar `plan.md` (`prompts/3-descomponer.md`) |
| Proceso | Creación de etiquetas, hitos, issues y sub-issues en GitHub | Backlog en GitHub, issue de proceso #75 y acta de planeación |

## Revisión humana

- Las decisiones de arquitectura no fueron tomadas por el agente: se tomaron de los ADR existentes.
- La planeación inicial con OpenCode y la revisión del proceso con Antigravity se centraron en documentación y backlog. La implementación asistida por Codex se detalla en «Uso de Codex».
- Antes del commit, el gerente de planeación y calidad revisó:
  - que los 12 IDs coincidan con `docs/drivers.md`;
  - que las estimaciones de los ítems superen las 4 h solo en el issue padre, nunca en los sub-issues;
  - que `plan.md` nombre solo ADR y componentes que ya existen en la vista de desarrollo;
  - que `tasks.md` cubra los 13 escenarios de `specs/005-pagar-reserva/spec.md`;
  - que la suma de las tareas de CU-05 sea 16 h y la de CU-04 sea 22 h.

## Correcciones hechas a mano

- Se ajustó el orden del backlog para que CU-01, CU-02 y CU-03 aparezcan antes que CU-04 por dependencia, aunque su prioridad sea P1.
- Se fijó una capacidad de 3 × 20 h = 60 h para la iteración 1 y se dejó fuera CU-06 para no superarla.
- Se marcó el acta como propuesta pendiente de firma del líder, porque `docs/equipo/roles.md` asigna el registro de actas a ese rol.
- Se registró que el tablero GitHub Projects no pudo crearse con el token disponible por falta del permiso `project`.
- Se corrigió la fecha de cierre de la iteración 1 en `docs/ceremonias/iteracion-01/acta-planeacion.md` (`2026-11-04` → `2026-12-04`) y se aclaró que los 25 sub-issues de CU-05 quedan sujetos a la aprobación previa de su `plan.md`.
- Se retiró de `specs/005-pagar-reserva/plan.md` la mención a un componente fuera de `docs/vistas/03-desarrollo.md` (*registro de tiempos de espera*) y se anotó en `## Decisiones pendientes` la alineación entre `ADR-006` (`ProcesarResultadoPago`) y la vista de desarrollo.
- Se separaron las entregas en ramas `docs/...` conforme a `docs/equipo/normas.md`, reteniendo `specs/005-pagar-reserva/tasks.md` hasta que el gerente de desarrollo apruebe `plan.md`.

## Uso de Claude Code (`yahirandresd`)

### Fases en que se usó

| Fase SDD / proceso | Uso | Salida revisada |
|---|---|---|
| Semana 0: arquitectura | Redacción de la visión (supuestos S-01 a S-17), los drivers (CU-01 a CU-12, EAC-01 a EAC-07 y matriz de priorización), los 11 ADR en estado propuesto, las vistas lógica y de desarrollo con sus fuentes PlantUML y `docs/arquitectura.md` | PR #1 |
| Semana 0: equipo | Propuesta de `docs/equipo/roles.md` y `normas.md`; después, `normas.md` completado con lo que acordó el equipo | PR #1 y PR #80 |
| Plantilla SDD | `AGENTS.md` completado con la arquitectura y las convenciones del proyecto | PR #1 |
| Fase 1: especificar | `spec.md` de CU-01 a CU-05 | PR #1 |
| Fase 2: planear | `plan.md` de CU-01 y CU-02, cada uno en una sesión aparte | PR #82 y PR #108 |
| Fase 3: descomponer | `tasks.md` de CU-01 y CU-02 | PR #103 y PR #160 |
| Fase 4: implementar | CU-04: T-28 reloj controlable, T-21 esquema SQL y T-22 repositorio de eventos en PostgreSQL, una sesión por tarea | PR #133, #198 y #205 |
| Proceso | Creación del tablero de GitHub Projects y carga de los issues; revisión de PR y de los planes y tareas de CU-04 y CU-05; publicación en los PR de las decisiones que tomó el equipo; skill `impeccable` para el estilo de las vistas; ajustes del acta de planeación | Tablero, issue #5 y PR #86, #105, #108, #121, #122, #156, #159, #163 y #182 |

### Decisiones que tomó el equipo, no el agente

- El estilo hexagonal, FastAPI y PostgreSQL. El agente presentó comparaciones (por ejemplo, FastAPI frente a Django, NestJS y .NET) y el equipo eligió.
- Cuáles de las aclaraciones que el agente propuso para las especificaciones se aceptaban.
- Los valores de las normas: canal, plazos, reuniones y consecuencia por incumplir.
- El alcance y el reparto de la iteración 1.
- Que `PagarReserva` aplique el resultado inmediato mediante `ProcesarResultadoPago`, como dice ADR-006 (PR #105).
- Ampliar DT-08 para que registrar y publicar eventos funcionen sin sesión en la iteración 1, y posponer a CU-10 el escenario 2 de CU-02 (PR #108).

### Correcciones hechas a mano o en revisión

- Plan de CU-01: en la revisión, `jesucr1st0` pidió decidir el acceso sin sesión y separar las dependencias por etapa. Se corrigió antes de aprobarlo (PR #82).
- Plan de CU-02: las tres decisiones pendientes que dejó el agente las resolvió el equipo, y la del escenario 2 se ajustó en la revisión (PR #108).
- La vista de desarrollo que redactó el agente no mostraba que `PagarReserva` usa `ProcesarResultadoPago`, como dice ADR-006. Lo detectó `SotoCarlos12` y el equipo decidió seguir el ADR.
- El agente estimó que CU-01 a CU-05 cabían en 21 h. El equipo los estimó en 51 h.
- Dos afirmaciones del agente sobre el enunciado se corrigieron al compararlas con el PDF: la revisión de la iteración 1 es en clase, y las dos pasarelas son una sugerencia, no una exigencia.

## Uso de Codex (`yahirandresd`)

Desde el 2026-12-02, `yahirandresd` usa Codex (OpenAI) para revisar los PR de `jesucr1st0` y `SotoCarlos12`. Claude Code se sigue usando para la implementación y el resto del trabajo. Codex compara cada PR con su `spec.md`, `plan.md` y `tasks.md`, los ADR, la vista de desarrollo y la regla de dependencia; `yahirandresd` lee sus observaciones y decide qué se publica como revisión y si se aprueba o se piden cambios. Los PR revisados con Codex y lo que se corrigió se registran aquí al cierre de la iteración 1.

## Uso de Codex (`SotoCarlos12`)

**Agente:** Codex de OpenAI. Se usó el enunciado, `AGENTS.md`, los prompts de SDD y los documentos de arquitectura y especificación del repositorio.

| Fase SDD o actividad | Uso de Codex | Evidencia |
|---|---|---|
| Fase 1, especificar | Redactó los cuatro escenarios de CU-08 sobre el vencimiento, el pago pendiente, la reserva pagada y la demostración con el reloj. | PR #84 |
| Fase 2, planear | Preparó los planes de Cartelera (CU-03) y Vencer reservas (CU-08), y actualizó el plan de Pago (CU-05) con lo que acordó el equipo y con el caso de una aprobación recibida tras el vencimiento. | PR #81, #102 y #105 |
| Fase 3, descomponer | Preparó `tasks.md` de CU-03 y CU-08. Tras su aprobación, registró los sub-issues en GitHub con sus estimaciones y dependencias. | PR #87 y #109, issues padre #4 y #9 |
| Fase 4, implementar | Preparó los DTO, el puerto y las pantallas de Cartelera, el puerto y el adaptador periódico de Vencer reservas, y la plantilla de Reserva. Se registró un commit por tarea. | PR #104, #106, #111, #118, #123 y #124 |
| Planeación y calidad | Ayudó a detectar issues duplicados, equilibrar las asignaciones, actualizar el acta y revisar cambios en GitHub. | Issues #77 y #78, PR #83 y #85 |

### Revisión humana y correcciones del equipo

- En CU-03, Jesús pidió que el cálculo del cupo quedara en el dominio para que Cartelera y Reserva compartieran la regla. Se incorporó a la descomposición y se registró la dependencia entre ambas tareas (PR #81 y #87, issues #88 y #33).
- En CU-08, Jesús observó que el vencimiento periódico podía coincidir con una confirmación de pago. El plan se ajustó para que la actualización compruebe que la reserva siga vigente y que haya alcanzado su vencimiento en la misma escritura (PR #84 y #102).
- En CU-05, el equipo confirmó que `PagarReserva` delega el resultado inmediato a `ProcesarResultadoPago`, conforme al ADR-006. El plan quedó en revisión con la pregunta sobre el alcance de la iteración cuando la reserva vence durante el cobro (PR #105).
- Antes de publicar la web de Cartelera, Carlos pidió agrupar el listado, el detalle y la conexión web en un solo PR. Se conservaron los tres commits individuales (PR #124).

### Iteración 2 · Uso de Codex por SotoCarlos12

| Actividad | Uso de Codex | Evidencia |
|---|---|---|
| Validar ingreso del organizador (CU-12) | Preparó y ejecutó comprobaciones HTTP en PostgreSQL 18 de los nueve escenarios de ingreso, vigencia y salida, incluido el recorrido del comprador sin sesión. Registró los resultados en `validacion.md`. | [PR #536](https://github.com/yahirandresd/boleteria-eventos/pull/536) |
| Validar consulta de reserva (CU-11) | Repitió la consulta tras cancelar un evento por la ruta integrada, comparó las filas antes y después y documentó cómo reproducir el fallo y reintento del reembolso tardío. | [PR #537](https://github.com/yahirandresd/boleteria-eventos/pull/537) |
| Validar mensajería de cancelación (CU-09) | Comprobó los escenarios 10–12 y registró el fallo de envío, el descarte de entregas pendientes y el cambio de adaptador mediante configuración. | [PR #540](https://github.com/yahirandresd/boleteria-eventos/pull/540) |
| Validar la emisión de boletas (CU-07) | Cotejó con ZXing cuatro QR de los escenarios 5 y 13 con sus códigos en PostgreSQL y sus adjuntos. Confirmó la consulta de las boletas del escenario 9 después del quinto fallo de envío. | [PR #542](https://github.com/yahirandresd/boleteria-eventos/pull/542) |
| Planeación y calidad | Contrastó las tareas cerradas con el tablero, calculó el reparto de las estimaciones y preparó el registro para que cada integrante confirme sus horas reales. | [Tablero](https://github.com/users/yahirandresd/projects/1) · [PR #547](https://github.com/yahirandresd/boleteria-eventos/pull/547) |

En la revisión de CU-11, Yahir solicitó una tabla final con los 11 escenarios y pasos que permitieran reproducir el fallo de reembolso. La corrección mantuvo la evidencia ejecutada en `main` y el enlace desde CU-07. Jesús y Yahir aprobaron la versión corregida antes de integrarla. [PR #537](https://github.com/yahirandresd/boleteria-eventos/pull/537)

## Pendiente

- Registrar al cierre de la iteración 1 los cambios que el equipo haya corregido manualmente al código o a los documentos generados por el agente.
- Confirmar que cada integrante puede explicar y modificar el código que aparece a su nombre.

## Uso de Codex (`jesucr1st0`)

| Fase SDD / proceso | Uso | Evidencia |
|---|---|---|
| Planeación y descomposición | Revisión de la arquitectura y del reparto de CU-04 para identificar tareas y dependencias. | Issue #5 y `specs/004-reservar-boletas/tasks.md` |
| Implementación | Preparación de los DTO, el puerto de entrada y los errores de reserva. También se prepararon los puertos de reloj y generación de códigos. | PR #110, #120, #121, #122, #125, #128 y #129 |
| Documentación | Renderizado de los diagramas PlantUML y actualización de las vistas lógica y de desarrollo. | PR #86 |
| Revisión | Comparación de planes y cambios con la especificación, los ADR y el alcance de cada tarea. | PR #82, #102, #103 y #124 |

### Revisión y ajustes

- Las decisiones de arquitectura y el alcance de la iteración se tomaron en equipo. Se aplazó el trabajo de dominio y el borrador de `Localidad` se conservó localmente.
- En la revisión de CU-01 se pidió separar las dependencias del núcleo de las de composición y dejar por escrito el acuerdo sobre el acceso del organizador. El autor ajustó el plan en el PR #82.
- Para los DTO, puertos y excepciones se hicieron comprobaciones puntuales de importación y del contrato de cada pieza. La validación integral de los escenarios de CU-04 queda pendiente.
