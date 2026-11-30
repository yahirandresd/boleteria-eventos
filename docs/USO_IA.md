# Declaración de uso de inteligencia artificial

> Registro inicial. Se actualiza al final de cada iteración con lo que el equipo corrigió a mano.

## Agente usado

- **Agente:** OpenCode, con el modelo Big Pickle.
- **Sesión:** trabajo del gerente de planeación y calidad (`SotoCarlos12`).
- **Fuentes cargadas manualmente:** `AGENTS.md`, `prompts/`, `docs/`, `specs/` y el enunciado del proyecto.

## Fases en que se usó

| Fase SDD / proceso | Uso | Salida revisada |
|---|---|---|
| Planeación | Construcción del backlog de 12 casos de uso a partir de `docs/drivers.md`, con prioridad, estimación, iteración y responsable propuesto | Issues #2 a #13 y `docs/ceremonias/iteracion-01/acta-planeacion.md` |
| Fase 2: planear | Generación de `specs/005-pagar-reserva/plan.md` desde `spec.md`, ADR y vista de desarrollo | `plan.md`, pendiente de aprobación del gerente de desarrollo |
| Fase 3: descomponer | Generación de `specs/005-pagar-reserva/tasks.md` con 25 tareas, estimación y responsable | `tasks.md`, pendiente de aprobación del gerente de desarrollo |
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

## Pendiente

- Registrar al cierre de la iteración 1 los cambios que el equipo haya corregido manualmente al código o a los documentos generados por el agente.
- Confirmar que cada integrante puede explicar y modificar el código que aparece a su nombre.
