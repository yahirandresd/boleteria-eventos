# ADR-011: Ejecutar PostgreSQL en contenedor y cargar los datos con scripts

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

El sistema debe instalarse desde cero con el README (PA-09), con un script de datos de demostración (PA-08), en los equipos de 3 personas (RN-01).

## Alternativas consideradas

- **A) Instalar PostgreSQL en cada equipo.** Sin Docker, pero con versiones y configuraciones distintas.
- **B) PostgreSQL en Docker Compose y la aplicación en Python local.** Misma base para todos y edición rápida del código.
- **C) Todo en contenedores.** Más uniforme y más lento de ajustar durante el desarrollo.

## Decisión

Se elige la opción B. El esquema es un script SQL versionado. Un script de Python carga organizador, eventos con localidades y compradores de prueba; los estudiantes y egresados están en el archivo del SIA simulado. Quien no pueda usar Docker puede apuntar `DATABASE_URL` a otro PostgreSQL.

## Consecuencias

### Positivas

- Instalación repetible en pocos pasos.

### Negativas y costos aceptados

- Los cambios de esquema se aplican recreando la base (DT-06).

### Riesgos asumidos

- Equipos sin Docker. Mitigación: `DATABASE_URL` configurable.

### Vistas que modifica

[Desarrollo](../vistas/03-desarrollo.md) y física (pendiente, iteración 1).
