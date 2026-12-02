# Plan: 005 Pagar reserva

El plan toma como base la [especificación de CU-05](spec.md) integrada en `main`. No rediseña la arquitectura: solo aterriza los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso.

## Decisiones que aplican

| ADR | Aplicación en CU-05 |
|---|---|
| ADR-001 | `PagarReserva` vive en `aplicacion/` y depende únicamente de puertos. El núcleo no conoce FastAPI, PostgreSQL ni ninguna pasarela. |
| ADR-002, ADR-003 | La pantalla de pago del comprador se sirve con FastAPI y se presenta con Jinja2. |
| ADR-004, ADR-005 | `RepositorioPagos` es un puerto de salida; la tabla de pagos y su índice único parcial quedan en `src/datos/esquema.sql`. El resultado se guarda dentro de la misma unidad de trabajo que bloquea la fila del evento. La llamada a la pasarela ocurre fuera de la transacción. |
| ADR-006 | `PasarelaPago.cobrar` devuelve referencia y resultado inicial. `PasarelaInmediata`, `PasarelaDiferida` y `EnrutadorPasarelas` son adaptadores. El pago se guarda como pendiente antes de cobrar. Para resultados inmediatos, el ADR indica invocar `ProcesarResultadoPago`. Procesar dos veces el mismo resultado no tiene efecto. |
| ADR-007 | `PASARELAS` y `PASARELA_ACTIVA` eligen los adaptadores al arrancar, sin editar código. `GeneradorCodigos` produce la referencia del pago. |
| ADR-008 | `Reloj.ahora()` decide si la reserva todavía está vigente y si la venta sigue abierta. La demostración usa `RelojControlable` sin tocar el núcleo. |
| ADR-009 | El comprador se identifica por documento, correo y celular; no hay contraseña. El documento debe coincidir con el de la reserva. |
| ADR-010 | Cada adaptador traduce su falla a errores del núcleo; la web convierte esos errores en mensajes. Las notificaciones y los reembolsos pendientes se dejan para CU-06 y CU-09. |
| ADR-011 | El esquema versionado y los datos de demostración permiten validar el caso de uso desde cero. |

## Componentes

Rutas relativas a la [vista de desarrollo](../../docs/vistas/03-desarrollo.md).

| Capa | Archivos o clases que intervienen | Escenarios |
|---|---|---|
| Entrada del núcleo | `src/hexagono/puertos/entrada/solicitud_pago.py`, `resultado_pago.py` y `pagar_reserva.py`: puerto ABC `PagarReserva` con DTO de solicitud y resultado. | 1–13 |
| Dominio | `src/hexagono/dominio/estado_pago.py` y `pago.py`: estados pendiente, aprobado, rechazado, reembolso pendiente y reembolsado; entidad `Pago` con referencia, monto, estado y tiempos. | 1–6, 9, 11 |
| Aplicación | `src/hexagono/aplicacion/servicio_pagar_reserva.py`: valida documento, vigencia y cierre; bloquea el intento pendiente; guarda el pago antes de cobrar y aplica el resultado por referencia. | 1–13 |
| Errores | `src/hexagono/errores/error_pago.py`: rechazo del núcleo para intentos inválidos o pagos simultáneos. | 4, 5, 7–10 |
| Puertos de salida | En `src/hexagono/puertos/salida/`: `RepositorioPagos` y `PasarelaPago`. Se reutilizan `RepositorioEventos`, `RepositorioReservas`, `UnidadDeTrabajo`, `GeneradorCodigos` y `Reloj` definidos en CU-04. | 1–13 |
| Persistencia | `src/datos/esquema.sql` agrega `pagos` con índice único parcial de un pago pendiente por reserva; `src/adaptadores/salida/persistencia/repositorio_pagos_postgresql.py` traduce filas a `Pago`. | 1–6, 9, 11 |
| Adaptadores de pago | `src/adaptadores/salida/pagos/pasarela_inmediata.py`, `pasarela_diferida.py` y `enrutador_pasarelas.py` (incluye el manejo del tiempo de espera de 10 s dentro de los adaptadores previstos en la vista de desarrollo). | 1–3, 11–13 |
| Web y composición | `src/adaptadores/entrada/web/plantillas/pago.html`, `src/adaptadores/entrada/web/pago.py`, `src/configuracion/adaptadores.py`, `src/datos/cargar_demostracion.py` y `src/main.py`. | 1–4, 7–8, 10, 12–13 |

## Flujo

Los diagramas de secuencia ESC-02 siguen pendientes (iteración 1). Este flujo sigue los escenarios de la especificación:

1. Recibir el documento y el identificador de la reserva desde la web.
2. Leer la reserva y el evento. Rechazar si el documento no coincide, si la reserva no está vigente según `Reloj`, si ya está pagada, vencida o anulada, o si la venta cerró a la hora de inicio.
3. Rechazar si ya existe un pago pendiente para la reserva; no se envía otro cobro.
4. Generar la referencia por `GeneradorCodigos`, guardar el pago como pendiente y confirmar la unidad de trabajo antes de llamar a la pasarela. El índice único parcial impide dos intentos pendientes simultáneos.
5. Llamar a `PasarelaPago.cobrar` fuera de la transacción con el monto en pesos enteros. Si no responde en el tiempo configurado, conservar el pago pendiente y pedir espera.
6. Si el resultado es pendiente, conservar el estado y mostrar el mensaje de espera. Para un resultado inmediato aprobado o rechazado, el ADR-006 indica delegar su aplicación a `ProcesarResultadoPago`. La aprobación cambia la reserva a pagada y el rechazo deja que siga vigente hasta su vencimiento. La integración de esta dependencia queda pendiente de confirmación.
7. Mostrar el resultado al comprador. Las confirmaciones posteriores, tardías o repetidas se dejan a CU-06; el reembolso automático y la entrega de boletas no son parte de este caso de uso.

## Datos

- `Pago`: identificador, reserva, referencia, monto, estado, creación y respuesta de la pasarela.
- `EstadoPago`: pendiente, aprobado, rechazado, reembolso pendiente o reembolsado. El último par se usa en CU-06 y CU-09.
- `Reserva`: se reutiliza la entidad de CU-04. Una aprobación cambia su estado a pagada al aplicar el resultado.
- `Evento`: se reutiliza para comprobar el cierre de venta.
- Montos en pesos enteros, sin decimales, de acuerdo con `AGENTS.md`.

## Fuera de alcance

- Procesar confirmaciones posteriores, tardías o repetidas (CU-06), incluidos reembolsos automáticos y notificaciones al comprador.
- Emitir boletas, generar QR o entregarlas por mensajería (CU-07).
- Marcar reservas vencidas de forma periódica (CU-08).
- Cancelar eventos o reembolsar por cancelación (CU-09).
- Consultar el estado de la reserva después del pago (CU-11).
- Integrar un proveedor real. El escenario 13 se demuestra agregando y seleccionando otro adaptador del puerto de pago, con cero archivos del núcleo modificados.

## Decisiones pendientes

- **Dependencia entre CU-05 y CU-06.** El [ADR-006](../../docs/adr/ADR-006-integracion-pasarelas.md) indica que `PagarReserva` usa `ProcesarResultadoPago` para el resultado inmediato. La [vista de desarrollo](../../docs/vistas/03-desarrollo.md) aún no muestra ese vínculo y CU-06 está previsto para la iteración 2. El equipo debe decidir con el gerente de desarrollo qué parte de CU-06 queda disponible para la integración de CU-05 y alinear la documentación y la planeación. Si cambia la decisión del ADR-006, el equipo debe registrarlo en un ADR nuevo. El plan queda pendiente de aprobación hasta que se resuelva esta dependencia.
