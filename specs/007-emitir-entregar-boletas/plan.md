# Plan: 007 Emitir y entregar boletas

El plan toma como base la [especificación de CU-07](spec.md) integrada en `main`. No rediseña la arquitectura: aterriza los ADR y la [vista de desarrollo](../../docs/vistas/03-desarrollo.md) en este caso de uso, y sigue el borrador de secuencia ESC-04 (PR #246).

Según la vista de desarrollo, `EntregarBoletas` usa `RepositorioBoletas`, `RepositorioNotificaciones`, `GeneradorCodigos`, `GeneradorQr`, `ServicioMensajeria` y `UnidadDeTrabajo`. Para bloquear el evento y volver a leer la reserva antes de emitir, el plan le agrega en la vista `RepositorioEventos` y `RepositorioReservas`, y registra el puerto nuevo `RepositorioSolicitudesEmision` en `EntregarBoletas` y `ProcesarResultadoPago`. El plan recoge dos contratos acordados con CU-06 y CU-11 en el [issue #8](https://github.com/yahirandresd/boleteria-eventos/issues/8):

- **Recuperación de la emisión.** CU-06 registra una solicitud de emisión pendiente en la tabla `solicitudes_emision` con `RepositorioSolicitudesEmision.registrar_pendiente(identificador_reserva, referencia_pago) -> bool`, en la misma transacción que aprueba el pago (Jesús, PR #341). CU-07 la retoma, la completa o la descarta.
- **Lectura de boletas para CU-11.** `RepositorioBoletas.listar_vigentes_por_reserva(identificador_reserva) -> list[Boleta]` devuelve las boletas emitidas y no anuladas, cada una con su código y su QR en PNG con Base64 puro.

## Decisiones que aplican

| ADR | Aplicación en CU-07 |
|---|---|
| ADR-001 | `ServicioEntregarBoletas` implementa el puerto de entrada `EntregarBoletas` y solo depende de puertos de salida. Las reglas del juego de boletas (una por cupo pagado y el valor de cada una) viven en `Boleta`, dentro de `dominio/`. El núcleo no genera códigos ni imágenes: usa `GeneradorCodigos` y `GeneradorQr`. |
| ADR-004, ADR-005 | Las boletas y las solicitudes de emisión se guardan en PostgreSQL. La emisión bloquea la fila del evento de la reserva (`obtener_con_bloqueo`), igual que CU-06 y CU-09, y vuelve a leer la solicitud y la reserva bajo ese bloqueo. Así una confirmación repetida, la tarea periódica y una cancelación no se cruzan (escenarios 4 y 14). El código de boleta es `UNIQUE` en la base como última defensa. |
| ADR-007 | `ServicioMensajeria` se elige con la variable `MENSAJERIA`: `MensajeriaConsola` o `MensajeriaArchivo`. Agregar otro servicio es agregar un adaptador y cambiar la variable, sin tocar el núcleo (escenarios 10 y 11). El QR se genera con `qrcode` y `Pillow` detrás de `GeneradorQr`, y los códigos con `secrets` detrás de `GeneradorCodigos`, que ya existe (128 bits, escenario 6). |
| ADR-010 | Las boletas y la notificación de entrega pendiente se guardan en la misma transacción. El envío ocurre después de confirmar. Si falla, la notificación queda «pendiente» con su intento y la tarea periódica la reintenta, hasta 5 intentos; luego queda en «atención manual» (DT-05). Costo aceptado: si el proceso cae después de enviar y antes de registrarlo, el comprador puede recibir el mismo mensaje dos veces. |
| ADR-011 | El esquema versionado agrega la tabla `boletas`. La recarga de la demostración borra primero las boletas de sus propias reservas. Sin migraciones, las copias existentes recrean la base (DT-06). |

ADR-006 y ADR-008 no aplican directamente: CU-07 no habla con pasarelas y no decide nada por la hora. ADR-009 no aplica: no hay pantallas.

## Componentes

Rutas relativas a la estructura de la [vista de desarrollo](../../docs/vistas/03-desarrollo.md). Los números son los escenarios de [spec.md](spec.md). La columna «Parte» sigue el reparto del issue #8: Yahir coordina y hace los códigos, el QR y la mensajería; Carlos hace el servicio de emisión y entrega.

### Núcleo

| Capa | Archivos o clases | Parte | Escenarios |
|---|---|---|---|
| Dominio | `dominio/boleta.py`: `Boleta` con identificador, reserva, código, QR, valor y estado (`emitida` o `anulada`). Una operación arma el juego completo de una reserva: una boleta por cupo pagado. Si la reserva tiene descuento, la primera boleta lleva el valor con descuento (`valor de la reserva − precio × (cantidad − 1)`) y las demás el precio de la localidad. | Carlos | 1, 2 |
| Dominio | `dominio/estado_boleta.py`: `EstadoBoleta`, con `emitida` y `anulada` (la usa CU-09). | Carlos | 1 |
| Entrada | `puertos/entrada/entregar_boletas.py`: puerto ABC `EntregarBoletas` con dos operaciones: `emitir(solicitud)`, que CU-06 llama después de confirmar el pago, y `procesar_pendientes()`, que llama la tarea periódica. `solicitud_entrega_boletas.py`: DTO con el identificador de la reserva. `resultado_entrega_boletas.py`: DTO con cuántas boletas se emitieron y el estado de la emisión y de la notificación. | Carlos | 1, 4, 8, 13 |
| Aplicación | `aplicacion/servicio_entregar_boletas.py`: `ServicioEntregarBoletas`. Emite el juego completo en una transacción y después envía (ver «Flujo»). En `procesar_pendientes` retoma las emisiones pendientes y reintenta las notificaciones de entrega pendientes. | Carlos | 1–5, 7–9, 12–14 |
| Salida | `puertos/salida/repositorio_boletas.py`: `RepositorioBoletas`. Agrega el juego de una reserva, dice si un código ya existe y lista las boletas vigentes de una reserva (`listar_vigentes_por_reserva`, la usan CU-09 y CU-11). | Carlos | 1, 4, 5, 7, 13 |
| Salida | `puertos/salida/repositorio_solicitudes_emision.py`: `RepositorioSolicitudesEmision`. `registrar_pendiente` lo agrega Jesús en CU-06; CU-07 agrega listar las pendientes, leer una con su estado y marcarla `completada` o `descartada`. | Jesús y Carlos | 4, 13, 14 |
| Salida | `RepositorioNotificaciones` (CU-06) agrega listar las notificaciones de entrega pendientes y guardar el resultado de un intento (estado e intentos). El alta usa `guardar_si_no_existe`, que ya existe. | Carlos | 4, 7–9, 12 |
| Salida | `UnidadDeTrabajo` agrega `boletas` y `solicitudes_emision`, para que se guarden en la misma transacción que la reserva y las notificaciones. | Carlos y Jesús | 1, 4, 13 |
| Salida | `puertos/salida/generador_qr.py`: `GeneradorQr`, que recibe un código y devuelve el PNG del QR en Base64 puro. | Yahir | 1, 7 |
| Salida | `puertos/salida/servicio_mensajeria.py`: `ServicioMensajeria`, que envía un mensaje (destinatario, asunto, texto e imágenes adjuntas) o lanza un error del núcleo si no pudo. `puertos/salida/mensaje.py`: DTO del mensaje. | Yahir | 1, 7–11 |
| Errores | `errores/error_mensajeria.py`: `ErrorMensajeria`, que traducen los adaptadores cuando el servicio falla (ADR-010). `errores/error_emision.py`: `ErrorEmision`, cuando se agotan los 3 intentos de código de una boleta. | Yahir y Carlos | 7, 13 |

### Adaptadores (Yahir: códigos, QR y mensajería; Carlos: persistencia y tarea periódica)

| Archivos o clases | Parte | Escenarios |
|---|---|---|
| `adaptadores/salida/codigos/generador_codigos_seguro.py`: ya existe con `secrets` y 128 bits. CU-07 lo reutiliza y la validación revisa que sigue igual (escenario 6). | Yahir | 5, 6 |
| `adaptadores/salida/qr/generador_qr_imagen.py`: `GeneradorQrImagen` con `qrcode` y `Pillow`. El QR contiene solo el código de la boleta. `requirements.txt` agrega `qrcode` y `Pillow` con versión fija. | Yahir | 1 |
| `adaptadores/salida/mensajeria/mensajeria_consola.py`: `MensajeriaConsola`, que imprime el mensaje con los códigos y deja constancia de cada imagen adjunta. | Yahir | 1, 10 |
| `adaptadores/salida/mensajeria/mensajeria_archivo.py`: `MensajeriaArchivo`, que agrega cada mensaje como una línea JSON al archivo `mensajes.jsonl` de la carpeta de trabajo, con las imágenes en Base64. `.gitignore` excluye ese archivo. Para la demostración de fallas, la variable `MENSAJERIA_FALLA=si` hace que el adaptador lance `ErrorMensajeria` sin escribir. | Yahir | 7–10 |
| `configuracion/adaptadores.py`: lee `MENSAJERIA` y carga la clase como hace con las pasarelas; valida al arrancar que implemente `ServicioMensajeria`. `.env.example` agrega `MENSAJERIA` con `MensajeriaConsola`. | Yahir | 10, 11 |
| `adaptadores/salida/persistencia/repositorio_boletas_postgresql.py` y `repositorio_solicitudes_emision_postgresql.py` (las operaciones de CU-07); `repositorio_notificaciones_postgresql.py` agrega las de CU-07; `unidad_de_trabajo_postgresql.py` crea los repositorios nuevos. | Carlos | 1, 4, 5, 7–9, 12–14 |
| `src/datos/esquema.sql`: tabla `boletas` (identificador, reserva, código `UNIQUE`, QR, valor y estado `emitida` o `anulada`). La tabla `solicitudes_emision` la crea Jesús en el PR #341. `src/datos/cargar_demostracion.py` borra primero las boletas de sus reservas. | Carlos | 1, 5, 6 |
| `adaptadores/entrada/periodico/entregar_boletas.py`: `TareaEntregarBoletas`, que llama a `EntregarBoletas.procesar_pendientes()` en cada ciclo de la tarea periódica (cada 30 segundos, vista de procesos). | Carlos | 8, 9, 12–14 |
| `main.py`: compone `ServicioEntregarBoletas` con sus puertos, lo pasa a `ServicioProcesarResultadoPago` (CU-06) y agrega `TareaEntregarBoletas` al ciclo periódico. | Yahir | 1–14 |

## Flujo

Sigue ESC-04 (PR #246).

**Emisión** (`emitir`, llamada por CU-06 después de confirmar el pago, o por `procesar_pendientes`):

1. Abre la `UnidadDeTrabajo`, bloquea el evento de la reserva y vuelve a leer la solicitud de emisión y la reserva.
2. Si no hay solicitud o no está `pendiente`, termina sin cambios. Sin solicitud, la compra no era viable y CU-06 no la registró (escenario 3). Si ya está `completada` o `descartada`, una aprobación repetida no crea otro juego (escenario 4).
3. Si la reserva está `anulada`, marca la solicitud `descartada`, confirma y termina sin boletas ni notificación (escenario 14).
4. Si la reserva está `pagada`, obtiene un código por boleta con `GeneradorCodigos`. Si el código ya existe en `RepositorioBoletas` o en el mismo juego, pide otro, hasta 3 intentos por boleta (escenario 5). Pide el QR de cada código a `GeneradorQr`.
5. Si una boleta agota los 3 intentos, lanza `ErrorEmision` y revierte: no queda ninguna boleta ni notificación, y la solicitud sigue `pendiente` para el próximo ciclo (escenario 13).
6. Con el juego completo, guarda las boletas, guarda la notificación de entrega pendiente con `guardar_si_no_existe` (clave `entrega` e identificador de reserva), marca la solicitud `completada` y confirma, todo en la misma transacción (escenarios 1 y 2).

**Envío** (después de confirmar, fuera de la transacción):

7. Arma el mensaje con el nombre del evento y las boletas con su código y su QR, y lo envía por `ServicioMensajeria`.
8. En una transacción corta registra el intento: «enviada» si salió, o «pendiente» si falló (escenarios 1 y 7). Las boletas ya quedaron guardadas, así que un fallo no las pierde y CU-11 las muestra.

**Tarea periódica** (`procesar_pendientes`, cada ciclo):

9. Por cada solicitud de emisión `pendiente`, repite la emisión (pasos 1–8) (escenarios 13 y 14).
10. Por cada notificación de entrega `pendiente`, vuelve a leer la reserva. Si está anulada o la notificación ya está «descartada», no envía nada (escenario 12). Si sigue pagada, reenvía las mismas boletas, leídas con `listar_vigentes_por_reserva`, sin emitir otras (escenario 8). Al quinto intento fallido la deja en «atención manual» y no la vuelve a reintentar (escenario 9).

Dos ciclos o una confirmación repetida que llegan a la vez se ordenan por el bloqueo del evento: el segundo encuentra la solicitud `completada` y no emite otra vez.

## Datos

- `Boleta`: código único de 128 bits, QR en PNG con Base64 puro, valor y estado (`emitida`, `anulada`). Una por cupo pagado.
- `Reserva`: solo se emiten boletas de una reserva `pagada`. Con la emisión pendiente sigue `pagada` y descuenta su cupo (vista lógica).
- Solicitud de emisión (tabla `solicitudes_emision`, de CU-06): identificador de reserva (clave), referencia del pago y estado `pendiente`, `completada` o `descartada`.
- `Notificacion` de tipo `entrega`: una por reserva, con el contacto de la reserva, estado «pendiente», «enviada», «atención manual» o «descartada» (CU-09) y contador de intentos.

## Validación prevista

- **Escenarios 1 y 2:** en PostgreSQL, 2 boletas por reserva con códigos distintos, valores 40000 y 40000 para el público general y 20000 y 40000 para estudiante. Leer cada QR y comprobar que devuelve su código.
- **Escenarios 4 y 13–14:** tres confirmaciones de la misma aprobación y dos ciclos simultáneos de la tarea periódica: exactamente 2 boletas y 1 notificación. Para el 13, un generador de códigos de prueba que repite códigos ya emitidos; se configura solo en la copia de validación. Para la recuperación tras reinicio (acordada en el #8): detener la aplicación después de guardar el pago y antes de emitir, arrancarla de nuevo y comprobar que el ciclo emite las 2 boletas.
- **Escenarios 7–9:** `MensajeriaArchivo` con `MENSAJERIA_FALLA=si`. Registrar los intentos y el paso a «atención manual» al quinto.
- **Escenarios 10 y 11:** cambiar `MENSAJERIA` de consola a archivo y registrar que `git diff` no muestra archivos de código ni del núcleo.
- **Escenario 6:** revisar los 6 códigos y el generador.
- **Escenario 12:** anular la reserva y comprobar que el reintento no escribe en el archivo.

## Fuera de alcance

- Aplicar el resultado del pago, registrar la solicitud de emisión y los reembolsos (CU-06).
- Anular boletas y el aviso de cancelación (CU-09).
- Mostrar las boletas al consultar la reserva (CU-11).
- Un servicio de mensajería real (correo o SMS): solo consola y archivo.
- Reenviar boletas a pedido del comprador.

## Decisiones pendientes

- **Quién envía los avisos de CU-06 y CU-09.** La vista de desarrollo solo le da `ServicioMensajeria` a `EntregarBoletas`. `ProcesarResultadoPago` y `CancelarEvento` guardan sus avisos pendientes, pero ningún caso de uso los envía. Propuesta: que `procesar_pendientes` envíe las notificaciones pendientes de **todos** los tipos con su contenido guardado, con los mismos 5 intentos. El aviso de cancelación arma su texto al enviar según el estado del pago (plan de CU-09), así que para ese tipo `EntregarBoletas` también necesitaría `RepositorioPagos`, y la vista se actualizaría. La otra opción es un puerto de entrada aparte para enviar avisos, que también cambia la vista. Se decide con Jesús y Carlos en el issue #8 antes de las tareas.
