# ADR-006: Integrar las pasarelas con un puerto común y resultado asíncrono

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

Un pago puede quedar aprobado, rechazado o pendiente, y la confirmación puede llegar tarde o repetida (EAC-04, R-02). La pasarela es intercambiable (RT-04, EAC-01, PA-04) y el reembolso se hace por el mismo medio de pago, aunque la pasarela activa haya cambiado.

## Alternativas consideradas

- **A) Solo respuesta inmediata.** Simple, pero no admite pagos pendientes.
- **B) Consultar periódicamente a la pasarela.** Funciona sin notificaciones, pero retrasa la confirmación y obliga a todas a ofrecer consulta.
- **C) Puerto que devuelve un resultado inicial, más un puerto de entrada que recibe resultados posteriores.** Cubre las dos formas; exige idempotencia.

## Decisión

Se elige la opción C:

- Puerto de salida `PasarelaPago`: `cobrar` devuelve referencia y resultado (aprobado, rechazado o pendiente); `reembolsar` usa la referencia original.
- Puerto de entrada `ProcesarResultadoPago`: lo usan el caso de uso de pago, cuando el resultado es inmediato, y el adaptador web que recibe la confirmación.
- El pago se guarda como pendiente antes de llamar a la pasarela. Procesar un resultado ya aplicado no tiene efecto.
- Dos pasarelas simuladas: `PasarelaInmediata` (responde al cobrar) y `PasarelaDiferida` (queda pendiente y confirma después).
- El adaptador `EnrutadorPasarelas` implementa el puerto: cobra con la pasarela activa y reembolsa con la que emitió la referencia.

## Consecuencias

### Positivas

- El núcleo no distingue qué pasarela cobra.
- Se puede cambiar de pasarela con pagos anteriores sin perder reembolsos.

### Negativas y costos aceptados

- Todo resultado se trata como posible repetición.

### Riesgos asumidos

- Que el proceso caiga después de cobrar y antes de guardar el resultado: el pago queda pendiente hasta la confirmación (DT-01).
- Confirmaciones falsas: la pasarela simulada no firma sus mensajes (DT-02).

### Vistas que modifica

[Lógica](../vistas/01-logica.md) y [Desarrollo](../vistas/03-desarrollo.md).
