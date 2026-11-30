# ADR-009: Identificar al comprador por sus datos y proteger la administración con sesión

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

El comprador se identifica con documento, correo y celular, sin contraseña. El enunciado no dice cómo ingresa el organizador (S-01), pero la administración debe protegerse (PA-02, EAC-06).

## Alternativas consideradas

- **A) Administración abierta.** Sin costo, pero cualquiera puede cancelar eventos.
- **B) Usuario y contraseña con sesión.** Suficiente para el alcance.
- **C) Proveedor de identidad externo.** Más seguro, pero agrega otra integración no pedida.

## Decisión

Se elige la opción B. La clave se guarda con `hashlib.scrypt` y sal, detrás del puerto `VerificadorClave`. La sesión viaja en una cookie firmada, `HttpOnly` y `SameSite=Lax`. El estado de una reserva se consulta con su identificador aleatorio y el documento del comprador.

## Consecuencias

### Positivas

- Las pantallas de administración rechazan todo acceso sin sesión.

### Negativas y costos aceptados

- No hay recuperación de contraseña (DT-03).

### Riesgos asumidos

- Sin contraseña, alguien puede reservar con el documento de otra persona y usar su descuento (DT-04). Lo impone el enunciado.

### Vistas que modifica

[Lógica](../vistas/01-logica.md) y [Desarrollo](../vistas/03-desarrollo.md).
