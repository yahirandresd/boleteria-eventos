# Vista lógica: modelo de dominio

> **Estado: borrador para revisión del equipo.** Las abstracciones clave del sistema de boletería. Para usuarios finales y analistas. Notación: UML.

## 1. Presentación principal

Muestra los conceptos del negocio y cómo se relacionan, sin métodos ni elementos técnicos. Estas abstracciones viven en `src/hexagono/dominio/` (ADR-001).

![Diagrama del modelo de dominio](../diagramas/01-logica.svg)

[Fuente PlantUML](../diagramas/01-logica.puml)

## 2. Catálogo de elementos

| Entidad | Qué representa | Atributos clave | Regla del negocio |
|---------|----------------|-----------------|-------------------|
| Evento | Concierto, obra o conferencia | nombre, fecha, hora de inicio, lugar, estado | Solo publicado se reserva; publicado, sus localidades no cambian |
| Localidad | Zona del escenario | nombre, aforo, precio | Cupo = aforo − pagadas − reservas vigentes |
| Comprador | Quien compra | documento, correo, celular | Máximo 4 boletas por evento y documento, entre vigentes y pagadas (S-16) |
| Reserva | Boletas apartadas | cantidad, creación, vencimiento, estado, valor, contacto | Un evento y una localidad; 1 a 4 boletas; 10 minutos |
| Tarifa | Precio según el público | tipo de público, porcentaje | 50 % estudiante, 30 % egresado, el mayor si es ambos; una boleta por evento |
| Pago | Un intento de pago | referencia, valor, estado | Un solo pago pendiente por reserva |
| Boleta | Derecho de ingreso | código, valor, estado | Una por cupo pagado; código único y aleatorio |
| Notificacion | Mensaje al comprador | destinatario, tipo, estado, intentos | Se reintenta si falla (ADR-010) |
| Organizador | Quien administra eventos | usuario | Ingresa con sesión (ADR-009) |

Ciclo de vida del Evento:

| Estado | Transiciones válidas |
|--------|----------------------|
| borrador | publicado, cancelado |
| publicado | cancelado |
| cancelado | (final) |

Ciclo de vida de la Reserva:

| Estado | Significado | Transiciones válidas |
|--------|-------------|----------------------|
| vigente | Boletas apartadas dentro del plazo | pagada, vencida, anulada |
| vencida | Terminó el plazo sin confirmación | pagada (confirmación tardía con cupo) |
| pagada | Pago confirmado; sus boletas están emitidas o con la emisión pendiente (CU-07) | anulada (cancelación del evento) |
| anulada | Se canceló el evento | (final) |

Ciclo de vida del Pago:

| Estado | Transiciones válidas |
|--------|----------------------|
| pendiente | aprobado, rechazado, reembolso_pendiente |
| aprobado | reembolso_pendiente |
| rechazado | reembolso_pendiente (solo si después se confirma el cobro de la misma referencia) |
| reembolso_pendiente | reembolsado |
| reembolsado | (final) |

`pendiente` pasa a `reembolso_pendiente` cuando la pasarela aprueba un pago que ya no se puede cumplir.

## 3. Justificación

- CU-04 a CU-09: de ellos salen Reserva, Pago, Boleta y Notificacion.
- EAC-03: el cupo se calcula en el dominio a partir del aforo y de las reservas.
- EAC-04 y ADR-006: los estados del Pago permiten ignorar resultados repetidos.
- EAC-05 y ADR-008: la vigencia depende del vencimiento y de la hora que entrega el Reloj.
- EAC-06: la Boleta tiene un código no consecutivo.
- EAC-07 y ADR-010: la Notificacion conserva su estado.

## 4. Comportamiento

Pendiente: diagramas de secuencia ESC-01 a ESC-06 (iteración 1).

## 5. Vistas relacionadas

- [Desarrollo](03-desarrollo.md): dónde viven estas entidades.
