# Plan: 009 Cancelar evento

El plan toma como base la [especificación de CU-09](spec.md) integrada en `main`. No rediseña la arquitectura: aterriza los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso, y sigue la secuencia del borrador ESC-06 con las correcciones de su revisión (PR #248).

Según la vista de desarrollo, `CancelarEvento` usa `RepositorioEventos`, `RepositorioReservas`, `RepositorioPagos`, `RepositorioBoletas`, `RepositorioNotificaciones`, `PasarelaPago`, `UnidadDeTrabajo` y `Reloj`. CU-09 reutiliza los reembolsos de CU-06 ([plan, PR #294](https://github.com/yahirandresd/boleteria-eventos/pull/294)) y las boletas y notificaciones de CU-07 ([especificación, PR #304](https://github.com/yahirandresd/boleteria-eventos/pull/304)); no crea una segunda forma de reembolsar ni de avisar.

## Decisiones que aplican

| ADR | Aplicación en CU-09 |
|---|---|
| ADR-001 | `ServicioCancelarEvento` implementa el puerto de entrada `CancelarEvento` y solo depende de puertos de salida. Las reglas de qué se puede cancelar y qué le pasa a cada reserva viven en `Evento` y `Reserva`, dentro de `dominio/`. |
| ADR-002, ADR-003 | La web del organizador muestra un resumen del evento con un botón de confirmación y luego el resultado o el rechazo, con Jinja2 y la plantilla base. |
| ADR-004, ADR-005 | Cancelar es una de las operaciones que bloquean la fila del evento (`SELECT ... FOR UPDATE`). Bajo ese bloqueo se cambia el evento, se anulan reservas y boletas, se marcan los pagos que hay que devolver y se guardan los avisos pendientes, todo en una sola transacción. Como reservar (CU-04) y aplicar un pago (CU-06) bloquean la misma fila, no se cruzan con la cancelación (escenario 8). |
| ADR-006 | Cada reembolso usa la referencia original del pago y la pasarela que lo cobró, por medio de `EnrutadorPasarelas` y `pasarelas_por_referencia`, aunque la pasarela activa haya cambiado (escenario 6). La solicitud a la pasarela ocurre **fuera** de la transacción que bloquea el evento. |
| ADR-007 | Pasarelas y servicio de mensajería se eligen por configuración; cambiar de mensajería no toca código (escenario 12). |
| ADR-008 | `Reloj.ahora()` decide si el evento ya inició: se cancela hasta antes de la hora de inicio y desde esa hora se rechaza (escenarios 7 y 13). |
| ADR-009 | Cancelar es una pantalla de administración: exige `SesionOrganizador` de CU-12 al ver y al enviar (escenario 9). |
| ADR-010 | El reembolso que falla queda en `reembolso_pendiente` y lo reintenta la tarea periódica. Los avisos se guardan como notificaciones pendientes en la misma transacción de la cancelación y se envían después, con la regla de reintentos de CU-07 (5 intentos, luego «atención manual», DT-05). |
| ADR-011 | El esquema agrega las columnas o tablas de boletas y notificaciones que definan CU-06 y CU-07; CU-09 solo agrega el estado «anulada» de la boleta y el tipo de aviso «cancelación». |

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los números son los escenarios de [spec.md](spec.md). La columna «Parte» sigue el reparto del [acta de planeación](../../docs/ceremonias/iteracion-02/acta-planeacion.md): Yahir coordina y hace el cambio de estado y la pantalla, Jesús los reembolsos y Carlos los avisos.

### Núcleo

| Capa | Archivos o clases | Parte | Escenarios |
|---|---|---|---|
| Dominio | `evento.py`: operación `cancelar(ahora)`. Pasa de `borrador` o `publicado` a `cancelado`; rechaza si ya está cancelado o si ya llegó la hora de inicio. El estado se revisa antes que la hora, igual que `publicar`. | Yahir | 1–3, 7, 13 |
| Dominio | `reserva.py`: operación `anular()`. Una reserva `vigente` o `pagada` pasa a `anulada`; una `vencida` conserva su estado (regla de la especificación). | Yahir | 1, 3, 4 |
| Dominio | Boleta de CU-07: operación `anular()` que cambia su estado a `anulada` y conserva el código. | Yahir | 1 |
| Dominio | `pago.py`: operación para marcar `reembolso_pendiente` un pago aprobado y luego `reembolsado`. Es la misma que usa CU-06; CU-09 no la duplica. | Jesús | 1, 5, 6 |
| Entrada | `puertos/entrada/cancelar_evento.py`: puerto ABC `CancelarEvento`. `solicitud_cancelacion_evento.py`: DTO con el identificador del evento. `resultado_cancelacion_evento.py`: DTO con el identificador, el nombre y el estado del evento, y cuántos reembolsos se solicitaron y cuántos quedaron pendientes. | Yahir | 1, 2, 7 |
| Aplicación | `aplicacion/servicio_cancelar_evento.py`: `ServicioCancelarEvento`. Orquesta la transacción de la cancelación y, después de confirmarla, pide los reembolsos y el envío de los avisos (ver «Flujo»). | Yahir | 1–8, 10, 11, 13 |
| Errores | `errores/error_cancelacion_evento.py`: `ErrorCancelacionEvento`, con el motivo: ya está cancelado, ya inició o no existe. | Yahir | 7 |
| Salida | `RepositorioReservas` agrega una operación para guardar el estado de varias reservas del evento (`listar_por_evento` ya existe). `RepositorioBoletas` (CU-07) agrega listar las boletas de una reserva y guardar su estado. `RepositorioPagos` agrega listar los pagos aprobados y pendientes de las reservas del evento. `RepositorioNotificaciones` (CU-06, CU-07) agrega guardar el aviso de cancelación y descartar la entrega pendiente de una reserva. | Yahir, Jesús y Carlos, cada uno su repositorio | 1, 3–6, 10, 11 |

### Reembolsos (Jesús)

| Archivos o clases | Escenarios |
|---|---|
| Reutiliza la solicitud de reembolso de CU-06: llama a `PasarelaPago.reembolsar(referencia)` por medio de `EnrutadorPasarelas`, registra `reembolsado` en una transacción corta y, si falla, deja `reembolso_pendiente` para la tarea periódica. El reembolso es idempotente por referencia (plan de CU-06), así que un reintento no devuelve dos veces. `ServicioCancelarEvento` la invoca una vez por cada pago marcado en la transacción. | 1, 5, 6, 8 |

### Avisos (Carlos)

| Archivos o clases | Escenarios |
|---|---|
| Tipo de notificación «cancelación», una por reserva pagada, con el contacto de esa reserva (S-16). El texto se arma **al enviar**, según el estado del pago en ese momento: «se reembolsan 80000» si ya está `reembolsado`, o «el reembolso está en trámite» si sigue `reembolso_pendiente`. Así, confirmar el reembolso después no genera un segundo aviso. | 1, 5, 6 |
| El envío reutiliza el de CU-07: `ServicioMensajeria` configurado, estados «pendiente», «enviada» y «atención manual», 5 intentos con la tarea periódica. | 10, 12 |
| La notificación de entrega pendiente de una reserva anulada pasa a «descartada» dentro de la transacción de la cancelación, y la tarea periódica no la reintenta. | 11 |

### Web del organizador y composición (Yahir)

| Archivos o clases | Escenarios |
|---|---|
| `adaptadores/entrada/web/cancelacion_evento.py`: `GET /cancelacion-evento?identificador_evento=...` muestra el resumen del evento y el botón «Confirmar cancelación»; `POST /cancelacion-evento` con `identificador_evento` y `confirmacion=si` llama a `CancelarEvento` y muestra el resultado o el rechazo. Sin `confirmacion=si` no llama al caso de uso. Ambas rutas exigen `SesionOrganizador` (CU-12): sin sesión responden con un `303` a `GET /ingreso` y no cambian nada. | 1, 2, 7, 9, 14 |
| `plantillas/cancelacion_evento.html`: confirmación, resultado (evento cancelado, reembolsos solicitados y pendientes) y rechazo. Sigue la plantilla base. | 1, 7, 14 |
| Desde la lista de borradores de la publicación (CU-12) y del detalle del evento del organizador se enlaza a la cancelación. | 2 |
| `main.py`: compone `ServicioCancelarEvento` con los repositorios, `EnrutadorPasarelas`, `Reloj` y la ruta. La tarea periódica existente reintenta reembolsos y avisos (CU-06, CU-07). | 1–14 |

## Flujo

Sigue ESC-06 (PR #248) con las correcciones de su revisión.

1. El organizador, con sesión, abre la cancelación y confirma. Sin confirmar, nada cambia (escenario 14).
2. **Transacción con el evento bloqueado.** `ServicioCancelarEvento` abre la `UnidadDeTrabajo`, lee el evento con `obtener_con_bloqueo` y le pide `cancelar(ahora)` con la hora de `Reloj`. Si se rechaza, revierte y el organizador ve el motivo (escenario 7).
3. En la misma transacción:
   - anula las reservas `vigentes` y `pagadas` del evento; las `vencidas` siguen igual (escenarios 3 y 4);
   - anula las boletas de las reservas pagadas, conservando su código (escenario 1);
   - marca `reembolso_pendiente` cada pago aprobado de esas reservas (escenarios 1, 5 y 6); un pago pendiente no se toca (escenario 4);
   - guarda un aviso de cancelación pendiente por reserva pagada y descarta la entrega pendiente de esas reservas (escenarios 1, 11);
   - confirma.
4. **Fuera de la transacción.** Por cada pago marcado, pide el reembolso a su pasarela original (Jesús). Si se confirma, pasa a `reembolsado` en una transacción corta; si falla, queda `reembolso_pendiente` para la tarea periódica (escenario 5). La cancelación ya quedó guardada y no se deshace.
5. Después envía los avisos pendientes (Carlos). Cada texto dice si el reembolso ya se hizo o está en trámite. Si la mensajería falla, el aviso queda «pendiente» con 1 intento (escenario 10).
6. El organizador ve el resultado: el evento cancelado y cuántos reembolsos se solicitaron y cuántos quedaron pendientes.

Si el proceso cae entre el paso 3 y los pasos 4 o 5, nada se pierde: los pagos ya están en `reembolso_pendiente` y los avisos en «pendiente», y la tarea periódica los retoma.

## Datos

- `Evento`: estado `cancelado` (ya existe en `EstadoEvento`).
- `Reserva`: estado `anulada` (ya existe en `EstadoReserva`).
- `Boleta` (CU-07): estado `anulada`, con el código conservado.
- `Pago`: estados `reembolso_pendiente` y `reembolsado` (ya existen en `EstadoPago`), y la referencia original con su pasarela en `pasarelas_por_referencia` (ADR-006).
- `Notificacion` (CU-06, CU-07): tipo «cancelación», destinatario de la reserva, estado «pendiente», «enviada», «atención manual» o, para la entrega descartada, «descartada», y contador de intentos.

## Dependencias

CU-09 no puede integrarse antes que estas piezas:

| Pieza | De quién | Para qué |
|---|---|---|
| Boletas y su repositorio (CU-07) | Carlos y Yahir | Anular las boletas emitidas (escenario 1) |
| Notificaciones, envío y reintentos (CU-06, CU-07) | Jesús y Carlos | Avisos y entrega descartada (escenarios 1, 5, 10–12) |
| Solicitud de reembolso idempotente y su reintento (CU-06) | Jesús | Escenarios 1, 5, 6 y 8 |
| `SesionOrganizador` (CU-12) | Yahir | Escenario 9 |

Mientras tanto se puede avanzar sin ellas: `Evento.cancelar`, `Reserva.anular`, los DTO, el puerto, el error y la parte de la transacción que solo cambia evento y reservas (escenarios 2, 3, 4, 7, 13 y 14).

## Validación prevista

- Con el reloj controlable en 2026-12-10 10:04 y los datos de demostración, se prepara cada escenario con su propio evento, para que un escenario no cambie el siguiente.
- En PostgreSQL se registra, antes y después: el estado del evento, de cada reserva, de cada boleta y de cada pago, y las notificaciones con su estado e intentos.
- El escenario 5 usa una pasarela simulada configurada para fallar al reembolsar y luego responder bien en el reintento.
- El escenario 6 cambia la pasarela activa entre el cobro de `pago-demo-06` y el de `pago-demo-07`.
- El escenario 8 se prueba con dos peticiones simultáneas y se comprueba que hay exactamente 1 reembolso y ninguna reserva vigente.
- El escenario 12 usa `MensajeriaArchivo` y registra que el cambio no tocó ningún archivo de código.
- El escenario 9 se prueba sin cookie y con una cookie alterada, en el `GET` y en el `POST`.

## Fuera de alcance

- La aprobación que llega después de cancelar: la resuelve CU-06 (S-07, escenario 4).
- Volver a publicar o «descancelar» un evento: cancelar es definitivo.
- Cancelar después de la hora de inicio.
- Pedir un motivo de cancelación.
- La consulta del comprador: CU-11 muestra el estado que conserva la reserva.
