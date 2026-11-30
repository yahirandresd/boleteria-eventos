# ADR-005: Persistir con repositorios, unidad de trabajo y bloqueo del evento

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

La persistencia debe quedar fuera del núcleo (RT-01, RT-02). El cupo se protege ante compras simultáneas (EAC-03, PA-03) y el máximo de 4 boletas se cuenta por evento, aunque se reserven localidades distintas a la vez.

## Alternativas consideradas

- **A) ORM con entidades mapeadas.** Menos código, pero acerca el dominio al modelo de tablas.
- **B) Repositorios con SQLAlchemy Core y traducción explícita.** Las filas no cruzan la frontera; hay que escribir la traducción.
- **C) psycopg con SQL directo.** Control total y más código repetido.

Para la concurrencia se compararon tres opciones: bloquear la fila de la localidad, bloquear la fila del evento, o validar y reintentar.

## Decisión

- Opción B: puertos de repositorio y `UnidadDeTrabajo` en el núcleo; SQLAlchemy Core con el controlador psycopg solo en `adaptadores/salida/persistencia/`.
- Reservar, aplicar el resultado de un pago, publicar y cancelar bloquean la fila del evento (`SELECT ... FOR UPDATE`). Bloquear solo la localidad no protege el límite por comprador.
- Las llamadas al SIA y a la pasarela se hacen fuera de la transacción, para no retener el bloqueo.
- Un índice único parcial impide dos pagos pendientes de la misma reserva. El código de boleta es único.
- Los valores se guardan en pesos enteros.

## Consecuencias

### Positivas

- El cupo queda protegido sin lógica de base de datos en el núcleo.

### Negativas y costos aceptados

- Solo se serializa el instante de guardar una reserva o el resultado de un pago del mismo evento. Las consultas, el SIA, el plazo de 10 minutos y el cobro ocurren sin bloqueo; los eventos distintos no se afectan entre sí.
- Hay que escribir la traducción entre filas y entidades.

### Riesgos asumidos

- R-01 y bloqueos cruzados. Mitigación: se bloquea siempre primero el evento.

### Vistas que modifica

[Desarrollo](../vistas/03-desarrollo.md).
