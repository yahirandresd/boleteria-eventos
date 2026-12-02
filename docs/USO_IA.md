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
- El agente no escribió código de producción.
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
