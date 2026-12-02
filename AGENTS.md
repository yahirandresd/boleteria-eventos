# AGENTS.md: Sistema de boletería para los eventos culturales

## Fuentes de verdad

- `docs/arquitectura.md`: mapa de la arquitectura (visión, drivers, ADR, vistas y glosario).
- `docs/drivers.md`, sección 1: catálogo de casos de uso. Es la lista de funcionalidades del sistema.
- `specs/`: una carpeta por caso de uso del catálogo, con el mismo número
  (`CU-03` → `specs/003-<nombre>/`), con `spec.md`, `plan.md`, `tasks.md` y `validacion.md`.
  La columna "Se especifica en" del catálogo enlaza cada caso de uso con su carpeta.
- Si el código contradice una especificación, gana la especificación.
- Si la especificación parece incorrecta o incompleta: detenerse y preguntar. No suponer.
- Las decisiones de arquitectura las toma el equipo. Un cambio de decisión es un ADR nuevo.

## Arquitectura

- Estructura general: un solo proceso web (ver `docs/adr/ADR-001-estilo-arquitectonico.md`).
- Organización interna del código: hexagonal (ADR-001, propuesto), según `docs/vistas/03-desarrollo.md`.
- Regla de dependencia: `src/hexagono/` no importa `adaptadores/`, `configuracion/` ni bibliotecas externas.
- Puertos: clases abstractas (`ABC`) en `src/hexagono/puertos/entrada/` y `src/hexagono/puertos/salida/`.
- El núcleo no lee la hora ni genera códigos: usa los puertos `Reloj` y `GeneradorCodigos` (ADR-007, ADR-008).
- Cada `plan.md` nombra los ADR que aplica y los puertos y adaptadores que toca, tal como están en la vista de desarrollo.
- Equivalencia con los prompts: "infraestructura" son los `adaptadores/`, y "composición" son `configuracion/` y `main.py`.
- Persistencia: PostgreSQL con SQLAlchemy Core detrás de repositorios y `UnidadDeTrabajo` (ADR-004, ADR-005).
- Los adaptadores se eligen por configuración (ADR-007).
- No se usa ninguna tecnología, librería o componente que no esté en un ADR o en el plan de la funcionalidad.

## Convenciones de código

- Lenguaje: Python 3.12.
- Una clase por archivo.
- Sin archivos `__init__.py` (paquetes de espacio de nombres).
- DTO en la entrada y en la salida de los casos de uso, como `dataclass` con tipos simples.
- Valores en pesos enteros.
- Sin pruebas automatizadas: se valida escenario por escenario en `validacion.md`.
- Nombres de clases, atributos y métodos según el glosario (sección 10 de `docs/arquitectura.md`).

## Estilos de las vistas

- El estilo de las plantillas de `src/adaptadores/entrada/web/plantillas/` se trabaja con la skill `impeccable`,
  guardada en `.claude/skills/impeccable/` (versión 4.8.2, licencia Apache 2.0).
- La skill se aplica dentro de las decisiones del proyecto: HTML de Jinja2 con CSS propio (ADR-002, ADR-003).
  No agrega frameworks, librerías de JavaScript, CSS de terceros ni pasos de compilación que no estén en un ADR.
- La plantilla solo presenta el DTO de salida y el mensaje del error: la skill cambia la presentación, no las reglas.
- El motor de la skill no se sube al repositorio: su lanzador lo descarga la primera vez y lo verifica
  con `scripts/engine-checksums.txt`.

## Forma de trabajar

- Una fase o una tarea por sesión.
- Ejecutar solo lo que pide el prompt de la fase indicada; no adelantar fases.
- Implementar una sola tarea de `tasks.md` a la vez.
- Un commit por tarea, con su ID y el del caso de uso: `T-xx <título> (CU-xx)`.
- Al terminar: listar los archivos creados o cambiados, marcar la tarea y detenerse.
- No inventar requisitos: lo que no esté en los documentos se marca con
  `[NECESITA ACLARACIÓN: <pregunta>]` en `spec.md` o se pregunta.
- No modificar archivos de `docs/` salvo que la persona lo pida.
