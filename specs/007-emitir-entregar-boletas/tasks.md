# Tareas: 007 Emitir y entregar boletas

Base: [especificación](spec.md) y [plan aprobado](plan.md). Todas las tareas son de la iteración 2. El reparto sigue el issue #8: `yahirandresd` coordina y hace los códigos, el QR, la mensajería y la composición; `SotoCarlos12` hace la emisión, el envío de avisos, la persistencia y las tareas periódicas.

| Responsable | Issue #8 | Este desglose |
|---|---|---|
| `yahirandresd` | 3,8 h | 3 h, más la coordinación con CU-06, CU-09 y CU-11, que no tiene tarea propia |
| `SotoCarlos12` | 8,2 h | 7,85 h |
| **Total** | **12 h** | **10,85 h** |

**Dependencias externas.**
- `solicitudes_emision` y `registrar_pendiente` los crea `jesucr1st0` en el PR #341 (CU-06). T-14, T-16, T-26 y T-28 esperan ese PR.
- CU-06 llama a `EntregarBoletas.emitir` al aprobar una compra viable y a `EnviarAvisos.enviar_de_reserva` al registrar una compra incumplible. Esas llamadas son tareas de CU-06; aquí solo se componen (T-34).
- CU-09 y CU-11 usan `listar_vigentes_por_reserva` (T-13 y T-25).

**Integración conjunta.** Cada puerto de salida que la aplicación ya usa va en el mismo PR que su adaptador PostgreSQL, con un commit por tarea, y antes de unirlo se comprueba que la aplicación arranca: T-13 con T-25, T-14 con T-26, T-15 con T-27 y T-16 con T-28.

Algunas tareas cambian archivos que también cambian CU-06, CU-09, CU-10 y CU-12 (`repositorio_notificaciones.py`, `unidad_de_trabajo.py`, `esquema.sql`, `cargar_demostracion.py`, `configuracion/adaptadores.py` y `main.py`); conviene no tenerlas abiertas a la vez.

## Etapa 1: núcleo

- [x] T-01 Definir el error de la mensajería
      Archivos: `src/hexagono/errores/error_mensajeria.py`
      Escenarios: 7–9
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: `ErrorMensajeria`, que lanzan los adaptadores cuando el servicio falla (ADR-010).

- [x] T-02 Definir el mensaje
      Archivos: `src/hexagono/puertos/salida/mensaje.py`
      Escenarios: 1, 7–11
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: DTO con destinatario, asunto, texto e imágenes adjuntas (nombre y PNG en Base64 puro).

- [x] T-03 Definir el puerto ServicioMensajeria
      Archivos: `src/hexagono/puertos/salida/servicio_mensajeria.py`
      Escenarios: 1, 7–11
      Depende de: T-01, T-02
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: envía un `Mensaje` o lanza `ErrorMensajeria`.

- [x] T-04 Definir el puerto GeneradorQr
      Archivos: `src/hexagono/puertos/salida/generador_qr.py`
      Escenarios: 1
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: recibe un código y devuelve el PNG del QR en Base64 puro.

- [x] T-05 Definir el error de la emisión
      Archivos: `src/hexagono/errores/error_emision.py`
      Escenarios: 13
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `ErrorEmision`, cuando una boleta agota los 3 intentos de código.

- [x] T-06 Definir los estados de la boleta
      Archivos: `src/hexagono/dominio/estado_boleta.py`
      Escenarios: 1
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `EstadoBoleta` con `emitida` y `anulada` (la usa CU-09).

- [x] T-07 Modelar la boleta y el juego de una reserva
      Archivos: `src/hexagono/dominio/boleta.py`
      Escenarios: 1, 2
      Depende de: T-06
      Estimación: 0,5 h
      Responsable: `SotoCarlos12`
      Nota: `Boleta` con identificador, reserva, código, QR, valor y estado. Una operación arma el juego completo: una boleta por cupo pagado. Con descuento, la primera vale `valor de la reserva − precio × (cantidad − 1)` y las demás el precio de la localidad (20000 y 40000 en el escenario 2).

- [x] T-08 Definir la solicitud de entrega de boletas
      Archivos: `src/hexagono/puertos/entrada/solicitud_entrega_boletas.py`
      Escenarios: 1, 4, 13, 14
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: el identificador de la reserva.

- [x] T-09 Definir el resultado de la entrega de boletas
      Archivos: `src/hexagono/puertos/entrada/resultado_entrega_boletas.py`
      Escenarios: 1, 4, 13, 14
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: cuántas boletas se emitieron y el estado de la emisión.

- [x] T-10 Definir el puerto EntregarBoletas
      Archivos: `src/hexagono/puertos/entrada/entregar_boletas.py`
      Escenarios: 1, 4, 13, 14
      Depende de: T-08, T-09
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `emitir(solicitud)` y `procesar_pendientes()`.

- [x] T-11 Definir la solicitud de envío de avisos
      Archivos: `src/hexagono/puertos/entrada/solicitud_envio_avisos.py`
      Escenarios: 1, 7
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: el identificador de la reserva.

- [x] T-12 Definir el puerto EnviarAvisos
      Archivos: `src/hexagono/puertos/entrada/enviar_avisos.py`
      Escenarios: 1, 7–9, 12
      Depende de: T-11
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `enviar_de_reserva(solicitud)` y `procesar_pendientes()`. Lo usan CU-06, CU-07 y CU-09.

- [x] T-13 Definir el repositorio de boletas
      Archivos: `src/hexagono/puertos/salida/repositorio_boletas.py`
      Escenarios: 1, 4, 5, 7, 13
      Depende de: T-07
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: agregar el juego de una reserva, decir si un código ya existe y `listar_vigentes_por_reserva(identificador_reserva) -> list[Boleta]` (emitidas y no anuladas; la usan CU-09 y CU-11). Se integra junto con T-25.

- [x] T-14 Retomar y cerrar las solicitudes de emisión
      Archivos: `src/hexagono/puertos/salida/repositorio_solicitudes_emision.py`
      Escenarios: 4, 13, 14
      Depende de: `RepositorioSolicitudesEmision` del PR #341
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: agrega listar las pendientes, leer una con su estado y marcarla `completada` o `descartada`. `registrar_pendiente` ya lo trae el #341. Se integra junto con T-26.

- [x] T-15 Listar, tomar y registrar los avisos pendientes
      Archivos: `src/hexagono/puertos/salida/repositorio_notificaciones.py`
      Escenarios: 4, 7–9, 12
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: listar las pendientes de una reserva y las de todas, tomar una pendiente para enviarla (con bloqueo, sin esperar si otra ejecución ya la tiene) y guardar el resultado de un intento. Se integra junto con T-27.

- [x] T-16 Agregar boletas y solicitudes a la unidad de trabajo
      Archivos: `src/hexagono/puertos/salida/unidad_de_trabajo.py`
      Escenarios: 1, 4, 13
      Depende de: T-13, T-14
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: atributos `boletas` y `solicitudes_emision`. Si el #341 ya agregó `solicitudes_emision`, solo se agrega `boletas`. Se integra junto con T-28.

- [ ] T-17 Enviar y reintentar los avisos
      Archivos: `src/hexagono/aplicacion/servicio_enviar_avisos.py`
      Escenarios: 1, 7–9, 12
      Depende de: T-03, T-12, T-13, T-15, T-16. Para integrarla y validarla con PostgreSQL, también T-28, que conecta el repositorio de boletas en la unidad de trabajo.
      Estimación: 1 h
      Responsable: `SotoCarlos12`
      Nota: por cada aviso pendiente, en su propia transacción: lo toma, comprueba que sigue «pendiente», arma el mensaje según su tipo, lo envía, registra el intento y confirma. Entrega: nombre del evento y boletas vigentes con código y QR; no se envía si la reserva está anulada (escenario 12). Compra incumplible: el contenido guardado por CU-06. Cancelación: texto según el estado actual del pago (plan de CU-09). Al quinto intento fallido, «atención manual» (escenario 9). Si otra ejecución ya tomó el aviso, lo salta.

- [ ] T-18 Emitir el juego completo y retomar las emisiones pendientes
      Archivos: `src/hexagono/aplicacion/servicio_entregar_boletas.py`
      Escenarios: 1–5, 13, 14
      Depende de: T-04, T-05, T-07, T-10, T-12, T-13, T-14, T-16
      Estimación: 1 h
      Responsable: `SotoCarlos12`
      Nota: bloquea el evento de la reserva y vuelve a leer la solicitud y la reserva. Sin solicitud pendiente, no hace nada (escenarios 3 y 4); con la reserva anulada, descarta la solicitud (escenario 14). Con la reserva pagada, obtiene los códigos (hasta 3 intentos por boleta, escenario 5) y el QR de cada uno; si se agotan, revierte y la solicitud sigue pendiente (escenario 13). Guarda boletas, aviso de entrega y solicitud completada en la misma transacción y, después de confirmar, llama a `EnviarAvisos.enviar_de_reserva`. `procesar_pendientes` repite esto por cada solicitud pendiente.

## Etapa 2: infraestructura

- [ ] T-19 Generar el QR con qrcode y Pillow
      Archivos: `src/adaptadores/salida/qr/generador_qr_imagen.py`
      Escenarios: 1
      Depende de: T-04, T-20
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Nota: `GeneradorQrImagen`. El QR contiene solo el código de la boleta y sale en PNG con Base64 puro (ADR-007).

- [x] T-20 Agregar las bibliotecas del QR
      Archivos: `requirements.txt`
      Escenarios: 1
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: `qrcode` y `Pillow` con versión fija, como las demás dependencias.

- [x] T-21 Enviar mensajes por la consola
      Archivos: `src/adaptadores/salida/mensajeria/mensajeria_consola.py`
      Escenarios: 1, 10
      Depende de: T-03
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Nota: `MensajeriaConsola` imprime el destinatario, el asunto, el texto con los códigos y una línea por cada imagen adjunta.

- [x] T-22 Guardar mensajes en un archivo
      Archivos: `src/adaptadores/salida/mensajeria/mensajeria_archivo.py`
      Escenarios: 7–10
      Depende de: T-03
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Nota: `MensajeriaArchivo` agrega cada mensaje como una línea JSON a `mensajes.jsonl`, con las imágenes en Base64. Con `MENSAJERIA_FALLA=si` lanza `ErrorMensajeria` sin escribir, para demostrar los escenarios 7–9.

- [x] T-23 Excluir el archivo de mensajes del repositorio
      Archivos: `.gitignore`
      Escenarios: 10
      Depende de: ninguna
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`

- [x] T-24 Crear la tabla de boletas
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1, 5, 6
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: identificador, reserva, código `UNIQUE`, QR, valor y estado (`emitida` o `anulada`). Sin migraciones, las copias existentes recrean la base (DT-06).

- [x] T-25 Guardar y leer boletas en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_boletas_postgresql.py`
      Escenarios: 1, 4, 5, 7, 13
      Depende de: T-13, T-24
      Estimación: 0,5 h
      Responsable: `SotoCarlos12`
      Nota: se integra junto con T-13.

- [x] T-26 Retomar y cerrar las solicitudes en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_solicitudes_emision_postgresql.py`
      Escenarios: 4, 13, 14
      Depende de: T-14
      Estimación: 0,5 h
      Responsable: `SotoCarlos12`
      Nota: las operaciones de T-14 sobre el adaptador que crea el #341. Se integra junto con T-14.

- [x] T-27 Tomar y registrar avisos en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_notificaciones_postgresql.py`
      Escenarios: 4, 7–9, 12
      Depende de: T-15
      Estimación: 0,5 h
      Responsable: `SotoCarlos12`
      Nota: tomar un aviso con `SELECT ... FOR UPDATE SKIP LOCKED` (plan, «Un solo envío por aviso»). Se integra junto con T-15.

- [ ] T-28 Crear los repositorios nuevos en la unidad de trabajo
      Archivos: `src/adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py`
      Escenarios: 1, 4, 13
      Depende de: T-16, T-25, T-26
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: se integra junto con T-16.

- [x] T-29 Borrar las boletas al recargar la demostración
      Archivos: `src/datos/cargar_demostracion.py`
      Escenarios: 1
      Depende de: T-24
      Estimación: 0,1 h
      Responsable: `SotoCarlos12`
      Nota: borra primero las boletas de sus propias reservas (ADR-011).

- [ ] T-30 Retomar las emisiones en la tarea periódica
      Archivos: `src/adaptadores/entrada/periodico/entregar_boletas.py`
      Escenarios: 13, 14
      Depende de: T-10
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: `TareaEntregarBoletas` llama a `EntregarBoletas.procesar_pendientes()`.

- [ ] T-31 Reintentar los avisos en la tarea periódica
      Archivos: `src/adaptadores/entrada/periodico/enviar_avisos.py`
      Escenarios: 8, 9, 12
      Depende de: T-12
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Nota: `TareaEnviarAvisos` llama a `EnviarAvisos.procesar_pendientes()`.

## Etapa 3: composición

- [ ] T-32 Cargar la mensajería y el generador de QR
      Archivos: `src/configuracion/adaptadores.py`
      Escenarios: 10, 11
      Depende de: T-19, T-21, T-22
      Estimación: 0,25 h
      Responsable: `yahirandresd`
      Nota: lee `MENSAJERIA` y carga la clase como hace con las pasarelas, validando al arrancar que implemente `ServicioMensajeria`. Crea `GeneradorQrImagen`.

- [ ] T-33 Agregar la variable de la mensajería
      Archivos: `.env.example`
      Escenarios: 10
      Depende de: T-32
      Estimación: 0,1 h
      Responsable: `yahirandresd`
      Nota: `MENSAJERIA` con `MensajeriaConsola`, y `MENSAJERIA_FALLA` comentada.

- [ ] T-34 Componer la emisión y el envío de avisos
      Archivos: `src/main.py`
      Escenarios: 1–14
      Depende de: T-17, T-18, T-28, T-30, T-31, T-32
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Nota: arma `ServicioEnviarAvisos` y `ServicioEntregarBoletas` (que recibe `EnviarAvisos`), y agrega las dos tareas al ciclo periódico: primero las emisiones y luego los avisos. Las conexiones de los otros casos se hacen en su propia composición y dependen de esta tarea:
      - CU-06: pasar `EntregarBoletas` y `EnviarAvisos` a `ServicioProcesarResultadoPago`, en la composición de CU-06 (`jesucr1st0`).
      - CU-09: pasar `EnviarAvisos` a `ServicioCancelarEvento`, en T-23 de CU-09.

## Etapa 4: validación

- [ ] T-35 Ejecutar y documentar la validación manual
      Archivos: `specs/007-emitir-entregar-boletas/validacion.md`
      Escenarios: 1–14
      Depende de: T-23, T-29, T-33, T-34
      Estimación: 1,5 h (`SotoCarlos12` 1 h, `yahirandresd` 0,5 h)
      Responsable: `SotoCarlos12`, con `yahirandresd`
      Nota: sigue la «Validación prevista» del plan.
      - Carlos: escenarios 1–5, 7–9 y 12–14, incluidas tres confirmaciones de la misma aprobación, dos ciclos simultáneos y dos envíos simultáneos del mismo aviso (un solo envío y un intento). La recuperación tras reinicio se valida con `jesucr1st0`, junto con el #345 de CU-06.
      - Yahir: escenarios 6, 10 y 11, y la lectura de cada QR, que debe devolver su código.
