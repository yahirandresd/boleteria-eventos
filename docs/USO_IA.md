# Declaración de uso de inteligencia artificial

> Registro inicial. Se actualiza al final de cada iteración con lo que el equipo corrigió a mano.

## Agente usado

- **Agentes:** OpenCode (modelo Big Pickle) en la planeación inicial; Antigravity en la revisión y corrección de proceso (2026-12-01).
- **Sesión:** trabajo del gerente de planeación y calidad (`SotoCarlos12`).
- **Fuentes cargadas manualmente:** `AGENTS.md`, `prompts/`, `docs/`, `specs/` y el enunciado del proyecto.

## Fases en que se usó

| Fase SDD / proceso | Uso | Salida revisada |
|---|---|---|
| Planeación | Construcción del backlog de 12 casos de uso a partir de `docs/drivers.md`, con prioridad, estimación, iteración y responsable propuesto | Issues #2 a #13 y `docs/ceremonias/iteracion-01/acta-planeacion.md` |
| Fase 2: planear | Generación de `specs/005-pagar-reserva/plan.md` desde `spec.md`, ADR y vista de desarrollo | `plan.md` corregido (sin componentes fuera de vista), pendiente de aprobación del gerente de desarrollo |
| Fase 3: descomponer | Generación preliminar de `specs/005-pagar-reserva/tasks.md` con 25 tareas | Retenido fuera del PR de `plan.md`: se cerrará solo después de aprobar `plan.md` (`prompts/3-descomponer.md`) |
| Proceso | Creación de etiquetas, hitos, issues y sub-issues en GitHub | Backlog en GitHub, issue de proceso #75 y acta de planeación |

## Revisión humana

- Las decisiones de arquitectura no fueron tomadas por el agente: se tomaron de los ADR existentes.
- OpenCode se usó en la planeación inicial y Antigravity en la revisión del proceso. Codex se usó después en las fases de SDD, incluida la implementación de las tareas documentadas en «Uso de Codex».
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

## Pendiente

- Registrar al cierre de la iteración 1 los cambios que el equipo haya corregido manualmente al código o a los documentos generados por el agente.
- Confirmar que cada integrante puede explicar y modificar el código que aparece a su nombre.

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
