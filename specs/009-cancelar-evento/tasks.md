# Tareas: 009 Cancelar evento

Base: [especificación](spec.md) y [plan aprobado](plan.md). Todas las tareas son de la iteración 2. El reparto sigue el plan: `yahirandresd` coordina y hace la transacción y la pantalla; `jesucr1st0` los reembolsos; `SotoCarlos12` hace los contratos y cambios de dominio independientes, además de los avisos.

| Responsable | Horas |
|---|---|
| `yahirandresd` | 4 h |
| `jesucr1st0` | 3 h |
| `SotoCarlos12` | 2,25 h |
| **Total** | **9,25 h** |

El issue #10 estima 12 h. La diferencia está en que CU-09 reutiliza el reembolso de CU-06 y el envío y los reintentos de avisos de CU-07, así que no los vuelve a construir.

**Dependencias externas.** Las tareas marcadas con CU-06 o CU-07 esperan esas piezas. Sin ellas se puede avanzar con T-01 a T-03, T-05 a T-07 y la parte de T-11 que solo cambia el evento y las reservas (escenarios 2, 3, 4, 7, 13 y 14). T-21 y T-22 esperan la sesión de CU-12 (T-18 y T-21 de sus tareas).

**Decisiones del desglose.**
- Para guardar las reservas anuladas se reutiliza `RepositorioReservas.actualizar_estado`, que ya existe; no hace falta una operación nueva.
- La recuperación de la emisión acordada en el issue #8 (`solicitudes_emision`) no agrega tareas aquí: una solicitud de una reserva anulada se descarta cuando CU-07 la reintenta (escenario 14 de CU-07).

Algunas tareas cambian archivos que también cambian CU-06, CU-07, CU-10 y CU-12 (`evento.py`, `repositorio_pagos.py`, `repositorio_notificaciones.py`, `esquema.sql`, `publicacion_evento.html` y `main.py`); conviene no tenerlas abiertas a la vez.

**Integración conjunta.** Agregar un método abstracto a un puerto que la aplicación ya usa deja incompleto su adaptador, y la aplicación falla al crearlo. Por eso cada puerto de salida va en el mismo PR que su adaptador PostgreSQL, con un commit por tarea, y antes de unirlo se comprueba que la aplicación arranca: T-08 con T-16, T-09 con T-17 y T-10 con T-18.

## Etapa 1: núcleo

- [x] T-01 Definir el rechazo de la cancelación
      Archivos: `src/hexagono/errores/error_cancelacion_evento.py`
      Escenarios: 7
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `ErrorCancelacionEvento` con el motivo: ya está cancelado, ya inició o no existe.

- [x] T-02 Cancelar el evento antes de su hora de inicio
      Archivos: `src/hexagono/dominio/evento.py`
      Escenarios: 1, 2, 7, 13
      Depende de: T-01
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Nota: `cancelar(ahora)` pasa de `borrador` o `publicado` a `cancelado`. Revisa el estado antes que la hora, igual que `publicar`. A las 18:59 de un evento de las 19:00 se cancela (escenario 13).

- [x] T-03 Anular una reserva
      Archivos: `src/hexagono/dominio/reserva.py`
      Escenarios: 1, 3, 4
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `anular()`. Una reserva `vigente` o `pagada` pasa a `anulada`; una `vencida` conserva su estado.

- [x] T-04 Anular una boleta
      Archivos: `src/hexagono/dominio/boleta.py`
      Escenarios: 1
      Depende de: `Boleta` de CU-07
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: `anular()` cambia el estado a `anulada` y conserva el código.

- [x] T-05 Definir la solicitud de cancelación
      Archivos: `src/hexagono/puertos/entrada/solicitud_cancelacion_evento.py`
      Escenarios: 1, 2, 7, 14
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: el identificador del evento.

- [x] T-06 Definir el resultado de la cancelación
      Archivos: `src/hexagono/puertos/entrada/resultado_cancelacion_evento.py`
      Escenarios: 1, 2, 5, 7
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: identificador, nombre y estado del evento, y cuántos reembolsos se solicitaron y cuántos quedaron pendientes.

- [x] T-07 Definir el puerto CancelarEvento
      Archivos: `src/hexagono/puertos/entrada/cancelar_evento.py`
      Escenarios: 1, 2, 7
      Depende de: T-05, T-06
      Estimación: 0,1 h
      Responsable: `yahirandresd`

- [x] T-08 Leer y guardar las boletas de una reserva
      Archivos: `src/hexagono/puertos/salida/repositorio_boletas.py`
      Escenarios: 1
      Depende de: `RepositorioBoletas` de CU-07
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: listar las boletas de una reserva y guardar su estado. Se integra junto con T-16.

- [x] T-09 Listar los pagos de las reservas del evento
      Archivos: `src/hexagono/puertos/salida/repositorio_pagos.py`
      Escenarios: 1, 4, 5, 6
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Nota: pagos aprobados y pendientes de las reservas de un evento. Conserva los contratos que usan CU-05, CU-06 y CU-11. Se integra junto con T-17.

- [x] T-10 Descartar la entrega pendiente de una reserva
      Archivos: `src/hexagono/puertos/salida/repositorio_notificaciones.py`
      Escenarios: 11
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: el aviso de cancelación usa `guardar_si_no_existe`, que ya existe. Se integra junto con T-18.

- [x] T-11 Cancelar el evento en una sola transacción
      Archivos: `src/hexagono/aplicacion/servicio_cancelar_evento.py`
      Escenarios: 1–4, 6–8, 11, 13
      Depende de: T-02, T-03, T-04, T-07, T-08, T-09, T-10
      Estimación: 0,75 h
      Responsable: `yahirandresd`
      Nota: abre la `UnidadDeTrabajo`, bloquea el evento con `obtener_con_bloqueo` y le pide `cancelar` con la hora de `Reloj`; si se rechaza, revierte. En la misma transacción:
      - anula las reservas `vigentes` y `pagadas`;
      - anula sus boletas;
      - marca `reembolso_pendiente` **solo** los pagos aprobados. Un pago pendiente no se toca (escenario 4), aunque `Pago.marcar_reembolso_pendiente` también lo acepte;
      - guarda un aviso de cancelación por reserva pagada;
      - descarta su entrega pendiente;
      - confirma.
      El bloqueo del evento evita cruzarse con una reserva o un pago en curso (escenario 8).

- [x] T-12 Reembolsar los pagos que marcó la cancelación
      Archivos: servicio de reembolso de CU-06 (T-05 de sus tareas), en `src/hexagono/aplicacion/`
      Escenarios: 1, 5, 6, 8
      Depende de: T-05 de CU-06
      Estimación: 1 h
      Responsable: `jesucr1st0`
      Nota: por cada referencia, pide el reembolso a la pasarela original con `EnrutadorPasarelas` y fuera de la transacción del evento. Si se confirma, deja el pago `reembolsado` en una transacción corta; si falla, lo deja `reembolso_pendiente` para la tarea periódica. Es idempotente por referencia, así que un reintento no devuelve dos veces. Informa cuántos quedaron pendientes.

- [x] T-13 Armar el aviso de cancelación al enviarlo
      Archivos: `src/hexagono/aplicacion/servicio_enviar_avisos.py` (`EnviarAvisos`, de CU-07)
      Escenarios: 1, 5, 6, 10
      Depende de: `ServicioEnviarAvisos` de CU-07
      Estimación: 1 h
      Responsable: `SotoCarlos12`
      Nota: `EnviarAvisos` es el único que envía avisos (acuerdo del issue #8). Para el tipo «cancelación», el texto se arma al enviar, leyendo con `RepositorioPagos` el estado del pago en ese momento: «se reembolsan 80000» si ya está `reembolsado`, o «el reembolso está en trámite» si sigue `reembolso_pendiente`. Lleva el nombre del evento y dice que las boletas ya no son válidas. Un aviso por reserva, a su contacto (S-16). Confirmar el reembolso después no genera otro aviso.

- [ ] T-14 Pedir los reembolsos y los avisos después de confirmar
      Archivos: `src/hexagono/aplicacion/servicio_cancelar_evento.py`
      Escenarios: 1, 5, 6, 10
      Depende de: T-11, T-12, T-13, `EnviarAvisos` de CU-07
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Nota: por cada reserva pagada, primero pide su reembolso (T-12) y luego llama a `EnviarAvisos.enviar_de_reserva` con esa reserva, para que el aviso diga si el reembolso ya se hizo. La cancelación no se deshace en ningún caso, y cada resultado se guarda por separado:
      - Si el reembolso se confirma y falla la mensajería, el pago queda `reembolsado` y solo el aviso queda «pendiente» con 1 intento (escenario 10).
      - Si falla el reembolso, el pago queda `reembolso_pendiente` y el aviso se envía igual, con el texto «el reembolso está en trámite», y conserva su propio resultado (escenario 5).
      Los reembolsos pendientes los reintenta la tarea periódica de CU-06, y los avisos pendientes, `EnviarAvisos.procesar_pendientes`. Llena el resultado con los reembolsos solicitados y los pendientes.

## Etapa 2: infraestructura

- [x] T-15 Agregar el estado anulada a las boletas
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1
      Depende de: la tabla de boletas de CU-07
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: sin migraciones, las copias existentes recrean la base (DT-06).
      Cumplida: la tabla `boletas` que creó CU-07 en el PR #476 ya restringe `estado` a `emitida` o `anulada`, así que no hizo falta cambiar `esquema.sql`.

- [x] T-16 Leer y anular las boletas en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_boletas_postgresql.py`
      Escenarios: 1
      Depende de: T-08, T-15
      Estimación: 0,25 h
      Responsable: `yahirandresd`

- [x] T-17 Listar los pagos del evento en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_pagos_postgresql.py`
      Escenarios: 1, 4, 5, 6
      Depende de: T-09
      Estimación: 0,5 h
      Responsable: `jesucr1st0`

- [x] T-18 Descartar la entrega pendiente en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_notificaciones_postgresql.py`
      Escenarios: 11
      Depende de: T-10
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: la entrega pendiente pasa a `descartada`. La tarea periódica solo reintenta las `pendientes`, así que no la vuelve a enviar.

- [x] T-19 Simular una pasarela que falla al reembolsar
      Archivos: pasarela simulada de `src/adaptadores/salida/pagos/`
      Escenarios: 5
      Depende de: T-12
      Estimación: 0,75 h
      Responsable: `jesucr1st0`
      Nota: se configura para fallar en el primer reembolso y responder bien en el reintento. Se elige por configuración, sin tocar el núcleo (ADR-007).

## Etapa 3: web del organizador

- [ ] T-20 Crear la pantalla de cancelación
      Archivos: `src/adaptadores/entrada/web/plantillas/cancelacion_evento.html`
      Escenarios: 1, 7, 14
      Depende de: T-06
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Nota: resumen del evento con el botón «Confirmar cancelación», el resultado (evento cancelado, reembolsos solicitados y pendientes) o el motivo del rechazo. Si no llega el identificador, pide el código del evento.

- [ ] T-21 Conectar la cancelación con sesión y confirmación
      Archivos: `src/adaptadores/entrada/web/cancelacion_evento.py`
      Escenarios: 1, 2, 7, 9, 14
      Depende de: T-07, T-20, `SesionOrganizador` de CU-12 (T-18 de sus tareas)
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Nota: seguridad. `GET` y `POST /cancelacion-evento` exigen sesión: sin ella responden `303` a `GET /ingreso` y no cambian nada. Sin `confirmacion=si`, el `POST` no llama al caso de uso.

- [ ] T-22 Enlazar la cancelación desde la publicación de eventos
      Archivos: `src/adaptadores/entrada/web/plantillas/publicacion_evento.html`
      Escenarios: 2
      Depende de: T-21, la lista de borradores de CU-12 (T-21 de sus tareas)
      Estimación: 0,1 h
      Responsable: `yahirandresd`

## Etapa 4: composición

- [ ] T-23 Componer la cancelación
      Archivos: `src/main.py`
      Escenarios: 1–14
      Depende de: T-14, T-16, T-17, T-18, T-21
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Nota: arma `ServicioCancelarEvento` con los repositorios, `EnrutadorPasarelas`, `Reloj`, `EnviarAvisos` y la ruta. La tarea periódica reintenta reembolsos (CU-06) y avisos (`EnviarAvisos`, CU-07).

## Etapa 5: validación

- [ ] T-24 Ejecutar y documentar la validación manual
      Archivos: `specs/009-cancelar-evento/validacion.md`
      Escenarios: 1–14
      Depende de: T-19, T-22, T-23
      Estimación: 2 h (`yahirandresd` 1 h, `jesucr1st0` 0,5 h, `SotoCarlos12` 0,5 h)
      Responsable: `yahirandresd`, con `jesucr1st0` y `SotoCarlos12`
      Nota: sigue la «Validación prevista» del plan: un evento por escenario y, en PostgreSQL, el estado del evento, las reservas, las boletas, los pagos y las notificaciones antes y después.
      - Yahir: escenarios 1–4, 7, 9, 13 y 14.
      - Jesús: escenarios 5, 6 y 8. El 8 con dos peticiones simultáneas: exactamente 1 reembolso y ninguna reserva vigente.
      - Carlos: escenarios 10, 11 y 12. El 12 con `MensajeriaArchivo`, mostrando que el cambio no tocó código.
