# Validación manual · CU-06 Procesar resultado del pago

Este registro acompaña la [especificación](spec.md), el [plan](plan.md) y T-07. Los resultados vigentes están en la sección [Ejecución final con CU-07 conectado](#ejecución-final-con-cu-07-conectado).

## Preparación

1. Usar una base aislada de PostgreSQL 18 con el esquema de la revisión a validar, Python 3.12 y las pasarelas simuladas. Registrar el commit y la configuración de pasarela activa sin incluir credenciales.
2. Preparar la reserva y el intento de cada escenario por separado. Como base, usar dos boletas de General por 80000 pesos, reserva creada el 10 de diciembre de 2026 a las 10:00, vencimiento a las 10:10 y evento con inicio el 20 de diciembre a las 19:00. Las horas corresponden a Colombia.
3. Fijar el reloj controlable en el momento indicado y enviar al adaptador una confirmación JSON con `referencia` y `resultado`. Para comprobar el flujo inmediato de CU-05, usar el formulario de pago y la pasarela inmediata.
4. Antes y después de cada operación, registrar el estado y vencimiento de la reserva, el estado e intentos del pago, y los conteos de avisos, boletas y devoluciones por sus claves. Registrar también el resultado HTTP o el mensaje visible cuando aplique.

## Escenarios de aceptación · evidencia preliminar

Esta tabla registra las comprobaciones anteriores a la integración de CU-07. Los pendientes que aparecen aquí se resolvieron en la [ejecución final](#ejecución-final-con-cu-07-conectado).

| Escenario | Cómo ejecutarlo | Qué comprobar | Evidencia disponible |
|---|---|---|---|
| 1. Aprobación con reserva vigente | Confirmar a las 10:05 con venta abierta. | Pago aprobado, reserva pagada y dos boletas. | Se comprobaron los estados de pago y reserva con el servicio y PostgreSQL. Emisión pendiente de validar. |
| 2. Aprobación tardía viable | Confirmar a las 10:11 con cupo, sin superar el límite ni repetir descuento. Repetir en una reserva cuyo vencimiento aún no guardó la tarea periódica. | Pago aprobado, reserva pagada y dos boletas en cada variante, con valor original. | Reglas y transición comprobadas juntas en Python. En el #341, la aprobación tardía ya deja el pago aprobado, la reserva pagada y una solicitud pendiente. Falta ejecutar la emisión de CU-07. |
| 3. Aprobación incumplible | Ejecutar las cinco filas del escenario: sin cupo, evento iniciado, cancelación, límite y descuento repetido. | La reserva conserva su estado. Se devuelve por la pasarela original, hay un aviso y no se generan boletas. | Se ejecutaron las cinco variantes por HTTP. Cada una conservó el estado de la reserva y dejó un reembolso simulado y un aviso persistido. Queda pendiente observar el envío y verificar las boletas en el flujo completo. |
| 4. Rechazo inicial | Enviar rechazo a las 10:05 y consultar la reserva antes de vencer. | Pago rechazado y vencimiento original a las 10:10. | Pasó por HTTP: pago rechazado, reserva vigente, vencimiento intacto y cero avisos o devoluciones. |
| 5. Aprobaciones repetidas | Enviar la misma aprobación a las 10:05, 10:06 y 10:07. | Un solo pago aplicado, dos boletas y un aviso de entrega. | Tres aprobaciones a las 10:05, 10:06 y 10:07 conservaron el pago aprobado, la reserva pagada y la hora de la primera respuesta. Falta contar las boletas y el aviso de entrega con CU-07. |
| 6. Reembolso pendiente | Forzar un fallo en la devolución, restablecer la pasarela y ejecutar el reintento. | La reserva permanece vencida. El pago pasa de reembolso pendiente a reembolsado y se envía un solo aviso. | Con reserva vencida y falta de cupo, se perdió la respuesta de la primera devolución. Después de recrear la aplicación, el ciclo periódico dejó el pago reembolsado con dos intentos, un desembolso y un aviso persistido. Falta comprobar el envío. |
| 7. Referencia desconocida | Tomar una captura de estados y conteos, enviar una referencia que no existe y volver a comprobar. | No cambia ningún pago, reserva, boleta, devolución ni aviso. | El POST devolvió HTTP 204. Las filas de pagos, reservas, avisos y devoluciones simuladas quedaron idénticas antes y después. |
| 8. Rechazo posterior a aprobación | Aprobar, emitir las dos boletas y enviar un rechazo para la misma referencia. | Pago aprobado y reserva pagada. Se conservan los códigos originales y no aparece un reembolso. | Se comprobó que el rechazo no revierte el pago ni la reserva. Pendiente contrastar las dos boletas. |
| 9. Aprobación posterior a rechazo | Rechazar a las 10:05, vencer la reserva a las 10:10 y aprobar la misma referencia a las 10:11. | La compra no se aplica. Se guarda la intención de reembolso, la reserva sigue vencida y hay un aviso. Comprobar después devolución y ausencia de boletas. | Rechacé por HTTP a las 10:05, ejecuté el vencimiento a las 10:10 y aprobé por HTTP a las 10:11. La reserva siguió vencida con su plazo original. Quedaron un reembolso simulado y un aviso persistido. Falta comprobar el envío. |
| 10. Aprobación sobre reserva anulada | Anular a las 10:04 y enviar aprobación a las 10:05. Repetir la confirmación. | Estado de reserva inalterado, una sola devolución y un aviso, sin boletas. | Se comprobaron reserva anulada, una devolución simulada, un intento y un aviso persistido con el POST de la aplicación. Pendiente validar el envío y el conteo de boletas con CU-07. |

## Recuperación y compatibilidad

| Comprobación | Procedimiento y resultado esperado | Evidencia disponible |
|---|---|---|
| Confirmación en paralelo | Enviar dos aprobaciones para el mismo pago de una reserva anulada. Comprobar un solo aviso y el estado de reembolso. | Pasó con las dos confirmaciones concurrentes y el repositorio real. |
| Reversión atómica | Forzar un fallo tras insertar el aviso y antes de confirmar. Comprobar que se revierten el estado del pago y el aviso, y que al reintentar queda un solo aviso. | Pasó en un esquema aislado de PostgreSQL con el servicio real. |
| Respuesta de reembolso perdida | Aplicar la devolución en la pasarela simulada y perder su respuesta. Reiniciar, cambiar la pasarela activa y ejecutar el ciclo periódico. | Ambas pasarelas simuladas conservaron un solo desembolso por referencia. El estado local pasó a reembolsado con dos intentos. |
| Emisión interrumpida | Confirmar una compra viable y detener el proceso después de guardar el pago, antes de generar las boletas. Reiniciar y repetir la confirmación mientras se recupera la emisión. Comparar los códigos: exactamente dos boletas distintas y un aviso de entrega. Repetir anulando la reserva antes de recuperar y comprobar que no se emite. | Contrato acordado en el #8. Falta ejecutar el recuperador de CU-07. Tras reiniciar, lanzar dos recuperaciones simultáneas sobre la misma solicitud. Comprobar en PostgreSQL que termine completada, con exactamente dos boletas de códigos distintos y un aviso de entrega para esa compra. En la variante anulada, comprobar que la solicitud quede descartada sin boletas ni aviso de entrega. |
| Pago inmediato de CU-05 | Abrir el formulario y pagar una reserva vigente con la pasarela inmediata. Comprobar que la pantalla muestra el resultado y que se conservan los estados esperados. | El POST del formulario respondió HTTP 200 y mostró «Pago aprobado». PostgreSQL dejó pago aprobado y reserva pagada. Se repetirá con la versión final integrada. |

## Trazabilidad de la evidencia previa

- [T-04 #341](https://github.com/yahirandresd/boleteria-eventos/pull/341): confirmaciones, concurrencia y reversión atómica.
- [T-05 #343](https://github.com/yahirandresd/boleteria-eventos/pull/343): devolución sin duplicados, cambio de pasarela activa y reintento.
- [T-06 #342](https://github.com/yahirandresd/boleteria-eventos/pull/342): ruta HTTP conectada y devolución para una reserva anulada.
- [CU-07 #8](https://github.com/yahirandresd/boleteria-eventos/issues/8): contrato acordado para recuperar la emisión y comprobar concurrencia.

Estas comprobaciones se realizaron en esquemas aislados. T-07 se cierra cuando se ejecute y documente la validación conjunta de los diez escenarios.
## Ejecución del 8 de diciembre de 2026

Revisión validada: `122942d` (rama del #342 con T-04 y T-05). Usé las rutas reales de FastAPI por ASGI, PostgreSQL 18, el reloj controlable y un esquema descartable que se eliminó al terminar.

- **Escenarios 4 y 7:** se verificaron todos los estados y efectos disponibles. Para la referencia desconocida, comparé las cuatro tablas de pagos, reservas, avisos y devoluciones.
- **Escenarios 3, 6, 9 y 10:** pasaron las verificaciones de estados, conteo de devoluciones simuladas y avisos persistidos. El escenario 3 cubrió sus cinco variantes. En el 6, la falla se inyectó una sola vez después de desembolsar y se recreó la aplicación antes de ejecutar el ciclo periódico.
- **Escenarios 1, 5 y 8:** se verificaron los estados de pago y reserva. Falta contar y comparar las boletas. El escenario 2 conserva el pago pendiente en esta revisión.
- **Regresión de CU-05:** el formulario procesó un pago inmediato real de la aplicación con la pasarela simulada.
- **Pendiente de la versión integrada:** comprobar entrega efectiva de avisos, emisión de dos boletas, reanudación de una emisión interrumpida y ausencia de duplicados de boletas tras reiniciar. En esta revisión se verificaron los avisos guardados, no su envío.
## Registro de emisión tras reconectar

Validación del commit 76dbf58 del #341 en PostgreSQL 18 con un esquema aislado:

- Una aprobación vigente y dos aprobaciones tardías viables dejaron las reservas pagadas con una solicitud pendiente por reserva. Una de las tardías todavía figuraba vigente en la base.
- Se recreó el motor de conexiones y se enviaron dos confirmaciones simultáneas para la misma reserva. Ambas devolvieron aprobado. PostgreSQL conservó una sola solicitud, con su referencia y estado originales.
- La base rechazó asociar a una reserva el pago de otra. La aprobación de la reserva anulada quedó en reembolso pendiente y no creó una solicitud de emisión.

Esta prueba valida el lado de CU-06 y la persistencia de la solicitud. Falta ejecutar la recuperación del lado de CU-07 y contar las dos boletas y el aviso tras reiniciar.
## Comprobación conjunta de confirmaciones, emisión pendiente y reembolsos

En la revisión `6c5102d` del #342, con T-04 y T-05 incorporadas, envié por la ruta real dos aprobaciones: una para una reserva vencida viable y otra para una reserva anulada. Después volví a crear la aplicación y repetí las confirmaciones en paralelo. En PostgreSQL quedó una sola solicitud de emisión pendiente para la primera reserva, con el pago aprobado. Para la reserva anulada quedaron un solo desembolso, un intento y un aviso de reembolso. La prueba se ejecutó en un esquema aislado que se eliminó al terminar.

La prueba abarca el registro de la solicitud y el flujo de reembolso. La recuperación que materializa las boletas y el aviso de entrega sigue pendiente de CU-07.


## Validación pendiente de EnviarAvisos

Según el acuerdo del [issue #8](https://github.com/yahirandresd/boleteria-eventos/issues/8), CU-06 guarda el aviso de compra incumplible en la misma transacción que el resultado y solicita el primer envío después de confirmar. La tarea periódica reintenta ese mismo aviso. Esta comprobación se ejecutará cuando se integre el puerto y su implementación.

| Comprobación | Evidencia esperada en PostgreSQL y en la mensajería simulada |
|---|---|
| Primer envío tras confirmar | Al entrar al remitente, una segunda conexión ya ve el resultado del pago y el aviso pendiente. Si la transacción se revierte, no se llama al remitente. |
| Fallo de envío y reintento | Al fallar el primer envío, queda una fila pendiente con un intento. Tras un ciclo exitoso, la misma fila queda enviada con dos intentos. La confirmación repetida no crea otro aviso. |
| Límite de intentos | Con fallos continuos, el quinto deja el aviso en atención manual. Un ciclo posterior no lo reintenta. |


## Reversión de una aprobación al fallar el guardado de la solicitud

En la revisión 64bbb54 del #342, provoqué un fallo en PostgreSQL 18 al insertar la solicitud de emisión. El POST de confirmación respondió HTTP 500. El pago siguió pendiente, la reserva vigente y la tabla de solicitudes quedó vacía. Retiré el fallo, creé otra instancia de la aplicación y envié dos confirmaciones simultáneas de la misma referencia. Ambas respondieron HTTP 204. Quedaron el pago aprobado, la reserva pagada y una sola solicitud pendiente con la referencia original. Eliminé el esquema de prueba al terminar.

Esta ejecución comprobó la reversión y el reintento del registro de la solicitud. La emisión de boletas y el aviso de entrega se validarán con el recuperador de CU-07.


## Confirmaciones contradictorias en la ruta web

Validación en PostgreSQL 18 con la revisión 4221f63 del #342. Un resultado inválido recibió HTTP 422 sin cambiar los registros. Una aprobación válida recibió HTTP 204 sin cuerpo, dejó el pago aprobado y la reserva pagada y creó una solicitud pendiente. Recreé la aplicación y envié simultáneamente un rechazo y otra aprobación para la misma referencia. Ambos POST respondieron HTTP 204 sin cuerpo. Se conservaron la hora de la primera respuesta y la única solicitud, y no se registraron avisos ni desembolsos de reembolso. Eliminé el esquema aislado al terminar.

Esta comprobación cubre el tratamiento web del escenario 8 hasta el registro de la solicitud. Queda pendiente comparar las boletas emitidas y el aviso de entrega con CU-07.


## Recuperación tras un fallo al actualizar el aviso de reembolso

En PostgreSQL 18 con la revisión 4221f63, forcé un error al actualizar el aviso de compra incumplible después de que la pasarela simulada aplicara la devolución. La transacción de confirmación se revirtió: el pago quedó en reembolso pendiente con un intento y el aviso conservó su contenido. El desembolso ya estaba registrado una sola vez.

Retiré el fallo, cerré las conexiones y reintenté con una nueva instancia del servicio. El pago quedó reembolsado con dos intentos y un único desembolso. Se actualizó el contenido de la misma fila de aviso, que seguía pendiente de envío. Eliminé el esquema aislado al terminar.


## Compatibilidad entre pago inmediato y diferido

En PostgreSQL 18 con la revisión 4221f63 del #342, pagué dos reservas vigentes desde el formulario real. La pasarela inmediata mostró «Pago aprobado» y dejó la reserva pagada con una solicitud de emisión pendiente. La diferida mostró «Pago pendiente» y conservó la reserva vigente sin solicitud. Cambié la pasarela activa, recreé la aplicación y envié la aprobación diferida a POST /confirmaciones-pago. La ruta respondió HTTP 204 y dejó el pago aprobado y la reserva pagada. En total quedaron dos solicitudes pendientes, una por compra, y cero desembolsos de reembolso. Cada referencia conservó su pasarela original. Eliminé el esquema aislado.


## Recuperación de la solicitud en el repositorio de CU-07

Con el esquema y el repositorio de la revisión bcb743f de main en PostgreSQL 18, guardé una solicitud pendiente, cerré el motor de conexiones y la encontré de nuevo tras reconectar. Dos transacciones leyeron la solicitud pendiente y compitieron por marcarla completada o descartada. Solo una transición quedó guardada. La solicitud desapareció del listado de pendientes y los cierres posteriores y el alta repetida conservaron su estado terminal. Quedó una sola fila y eliminé el esquema de prueba.

Esta comprobación ejecuta el repositorio del #475. Sigue pendiente la prueba de punta a punta del servicio de recuperación, que debe emitir dos boletas y guardar un aviso de entrega.


## Toma concurrente de un aviso de entrega

Validé el repositorio de avisos de la revisión 8869452 de main en PostgreSQL 18. Una conexión tomó el aviso pendiente y mantuvo el bloqueo. Una segunda conexión intentó tomar la misma fila y la omitió. Revertí la primera transacción y una nueva ejecución pudo tomar la fila y registrar un intento como enviada. Después, el repositorio ya no la ofreció para reintento y el alta repetida conservó una sola fila. Eliminé el esquema aislado.

La prueba ejercita el repositorio de CU-07. El estado enviada se registró desde la prueba, sin invocar mensajería. La emisión y entrega completas siguen pendientes del servicio de CU-07.


## Fallo de emisión desde la confirmación HTTP

Validé la revisión 23164af del #478 en PostgreSQL 18. Inyecté en la aplicación un observador de EntregarBoletas que, al recibir la llamada, leyó por otra conexión el pago aprobado, la reserva pagada y la solicitud pendiente. Después lanzó ErrorEmision para simular el fallo. El POST respondió HTTP 204. Cerré las conexiones de prueba, recreé la aplicación y envié dos confirmaciones simultáneas. Ambas respondieron HTTP 204 y el observador solo había recibido la llamada inicial. Quedó una solicitud pendiente, sin boletas ni aviso de entrega. Eliminé el esquema aislado.

La prueba valida el comportamiento del POST cuando falla el primer intento. El observador se usó solo en la prueba manual. Falta ejecutar el recuperador real y contar las dos boletas y el aviso.

## Recuperación de punta a punta tras reinicio y dos reintentos simultáneos

Validé la revisión b36300f del #478 en PostgreSQL 18.0, con los servicios reales de CU-07 y MensajeriaArchivo. Envié un POST de aprobación y detuve el proceso justo al invocar la emisión, antes de entrar a su implementación. Desde otra conexión confirmé que quedaron el pago aprobado, la reserva pagada, una solicitud pendiente y cero boletas y avisos de entrega.

En un proceso nuevo, sobre la misma base, lancé simultáneamente dos instancias de la tarea de emisión compuestas por la aplicación. PostgreSQL dejó la solicitud completada, exactamente dos boletas con códigos distintos y un solo aviso de entrega en estado enviado con un intento registrado. La mensajería escribió una sola línea con dos imágenes QR. Eliminé el esquema aislado y el archivo temporal al terminar.

Esta ejecución cubre la recuperación por reinicio y la concurrencia para una compra viable. Los demás recorridos se verificaron en la ejecución final que sigue.

## Ejecución final con CU-07 conectado

Validación manual de la revisión `b36300f` del #478 en PostgreSQL 18.0. Usé las rutas de FastAPI, reloj controlable, pasarelas simuladas y MensajeriaArchivo. Cada variante tuvo sus propios datos y verifiqué los registros de PostgreSQL junto con los mensajes escritos. Los resultados de esta ejecución completan las comprobaciones parciales anteriores.

| Escenario | Resultado observado |
|---|---|
| 1. Aprobación vigente | Pago aprobado, reserva pagada, solicitud completada, dos códigos distintos y un aviso enviado con un intento y dos QR. |
| 2. Aprobación tardía viable | La reserva vencida quedó pagada y produjo dos boletas de 20.000 y 40.000 pesos sobre el valor original de 60.000. La variante aún marcada vigente produjo dos boletas de 40.000. Cada compra dejó un aviso enviado. |
| 3. Compra incumplible | Pasaron las cinco variantes: falta de cupo, evento iniciado, cancelación, límite por documento y descuento repetido. Cada pago se reembolsó por su pasarela original. Se mantuvo el estado de la reserva y quedó un aviso enviado, un desembolso y cero boletas. |
| 4. Rechazo | Pago rechazado, reserva vigente y vencimiento original a las 10:10. Cero boletas, avisos y desembolsos. |
| 5. Tres aprobaciones | A las 10:05, 10:06 y 10:07, los tres POST respondieron 204. Se conservaron la hora original, los mismos dos códigos y un solo aviso enviado. |
| 6. Reembolso pendiente | El primer fallo dejó la reserva vencida y envió un aviso de reembolso en trámite. El ciclo periódico de las 10:20 confirmó el reembolso: dos intentos, un desembolso, el mismo aviso enviado y cero boletas. |
| 7. Referencia desconocida | HTTP 204. El estado y los conteos de la compra de control quedaron iguales. |
| 8. Rechazo posterior | Pago aprobado, reserva pagada y los dos códigos originales intactos. Un aviso de entrega y cero reembolsos. |
| 9. Aprobación posterior a rechazo | Se reembolsó la referencia original, quedó la reserva vencida y se envió un solo aviso. Cero boletas. |
| 10. Aprobación de reserva anulada | Se mantuvo la reserva anulada. Un desembolso por la pasarela original, un aviso enviado y cero boletas. |

También pasó el pago inmediato de CU-05 desde el formulario: HTTP 200, pago aprobado, reserva pagada, dos boletas y un aviso enviado. La prueba de recuperación en procesos separados, descrita arriba, verificó dos boletas, un aviso y un único mensaje después del reinicio y las dos llamadas simultáneas. Eliminé los datos y archivos aislados al terminar.
