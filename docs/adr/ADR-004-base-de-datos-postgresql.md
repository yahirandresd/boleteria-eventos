# ADR-004: Usar PostgreSQL como base de datos

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

Se exige una base relacional (RT-02) y no vender sobre el cupo con compras simultáneas (EAC-03, PA-03). También se deben evitar dos pagos pendientes de una reserva y códigos repetidos (EAC-04, EAC-06).

## Alternativas consideradas

- **A) PostgreSQL.** Bloqueo de filas, restricciones e índices únicos parciales. Requiere un servidor.
- **B) SQLite.** Sin instalación, pero solo admite una escritura a la vez en todo el archivo y no bloquea filas.
- **C) MySQL.** Bloqueo de filas, pero sin índices únicos parciales, que aquí expresan "un solo pago pendiente por reserva".

## Decisión

Se elige la opción A, porque protege el cupo con bloqueo de filas y expresa las reglas de unicidad en el esquema.

## Consecuencias

### Positivas

- EAC-03 se puede demostrar con compras realmente simultáneas.

### Negativas y costos aceptados

- Cada integrante necesita un servidor en su equipo (ADR-011).

### Riesgos asumidos

- Diferencias entre equipos. Mitigación: misma versión para todos (ADR-011).

### Vistas que modifica

[Desarrollo](../vistas/03-desarrollo.md).
