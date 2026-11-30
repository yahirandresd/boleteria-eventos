# ADR-002: Usar Python con FastAPI en el backend

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

El backend es solo un adaptador de entrada web del hexágono (ADR-001). Debe permitir un núcleo sin framework (RT-01), componer adaptadores por configuración (RT-04), mostrar pantallas (RT-05) y caber en la capacidad de 3 personas (RN-01). RT-06 exige justificarlo frente a los drivers.

## Alternativas consideradas

- **A) FastAPI.** No impone modelos ni estructura al núcleo y sirve páginas con plantillas. La composición de adaptadores se escribe a mano.
- **B) Django.** Formularios y administración muy rápidos, pero su ORM y su administración invitan a usar los modelos como dominio y a saltarse los casos de uso (RT-01).
- **C) NestJS.** Contenedor de inyección incluido. Las interfaces de TypeScript no existen en ejecución y exigen tokens; sus decoradores pueden entrar al núcleo.
- **D) ASP.NET Core.** Los proyectos separados refuerzan la regla de dependencia, con más estructura que montar en dos semanas.

## Decisión

Se elige la opción A, con Python 3.12. Es la que menos condiciona el núcleo y exige menos piezas: este queda en Python puro y FastAPI solo aparece en `adaptadores/entrada/web/` y en `main.py`.

Bibliotecas de apoyo, todas fuera del núcleo: `uvicorn` (servidor), `python-multipart` (formularios) e `itsdangerous` (cookie firmada, ADR-009).

## Consecuencias

### Positivas

- El dominio y los casos de uso se leen y se modifican sin conocer el framework.

### Negativas y costos aceptados

- La composición y la seguridad de sesión se arman a mano.
- Python no impide importar un adaptador desde el núcleo: se vigila en la revisión.

### Riesgos asumidos

- Usar modelos de Pydantic en el núcleo. Mitigación: los DTO del núcleo son `dataclass`.

### Vistas que modifica

[Desarrollo](../vistas/03-desarrollo.md).
