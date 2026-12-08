# Validación manual de CU-04 · Reservar boletas

Se ejecutaron los 18 escenarios de [spec.md](spec.md) con la aplicación ASGI y PostgreSQL local. El registro indica las variaciones de horario y el alcance de la medición de vencimiento.

## Preparación

- Iniciar la aplicación conectada a PostgreSQL de demostración con el SIA simulado y el reloj controlable. Usar únicamente datos ficticios.
- Partir de los antecedentes de la especificación. Usar la hora de Colombia y restaurar los datos y el reloj entre escenarios y entre filas de ejemplos. Reiniciar el reloj de demostración cuando se necesite volver a una hora anterior.
- En los rechazos, comprobar el mensaje y que no se haya creado una reserva. Verificar el cupo con los datos persistidos y la hora de corte del escenario.
- En los escenarios simultáneos, preparar todas las solicitudes antes de enviarlas y comparar las respuestas con el estado final en PostgreSQL.

## Escenarios

| N.º | Acción | Resultado esperado |
|---|---|---|
| 1 | Como público general, reservar 4 boletas de General a las 10:00. | Reserva vigente, valor 160000, vencimiento a las 10:10 y cupo restante 96. |
| 2 | Ejecutar por separado las seis filas de clasificación, cantidad y localidad de la spec. | Valores 20000, 100000, 56000, 136000, 60000 y 80000 respectivamente. El descuento se aplica a una boleta. |
| 3 | Reservar una boleta de Palco de 33333 pesos como egresado y como estudiante, por separado. | Valores 23333 y 16667 respectivamente. |
| 4 | Con una reserva estudiantil vigente que ya usó el descuento, reservar otra boleta de General. | Nueva reserva vigente por 40000. |
| 5 | Con una única reserva estudiantil con descuento ya vencida, reservar una boleta de General. | Nueva reserva vigente por 20000. |
| 6 | Intentar reservar 0, -1 y 5 boletas de General. | Los tres intentos se rechazan con el rango permitido de 1 a 4. Cupo restante 100. |
| 7 | Ejecutar las cuatro filas de boletas pagadas, vigentes y solicitadas de la spec. | Se acepta únicamente 2 pagadas + 1 vigente + 1 solicitada. |
| 8 | Con una única reserva vencida de 4 boletas, solicitar 4 de General. | Se crea la nueva reserva vigente por 4 boletas. |
| 9 | Enviar a la vez solicitudes de 3 boletas de General y 3 de Preferencial con el mismo documento. | Una reserva creada y un rechazo por superar el máximo de 4 en el evento. |
| 10 | Dejar un cupo libre en Preferencial y solicitar 2 boletas. | Rechazo por falta de cupo. Sigue quedando un cupo. |
| 11 | Dejar cinco cupos en Preferencial y enviar a la vez 20 solicitudes de una boleta con documentos diferentes. | Cinco reservas creadas, quince rechazos por falta de cupo y cero boletas por encima del aforo. |
| 12 | Reservar 2 boletas de General a las 10:00 y adelantar el reloj hasta las 10:10. Medir la demostración. | Se recuperan los dos cupos en el instante límite. Menos de un minuto de demostración y cero archivos de código modificados. |
| 13 | Solicitar 1 boleta de General a las 18:59:59 y a las 19:00:00 del día de inicio, con datos independientes. | La primera se crea y la segunda se rechaza. |
| 14 | Solicitar 1 boleta de General usando un evento en borrador y luego uno cancelado. | Ambos intentos se rechazan e indican que el evento no está disponible. |
| 15 | Configurar el SIA simulado para que no responda en cinco segundos y solicitar 1 boleta. | Mensaje para reintentar, ninguna reserva creada y cupo de General en 100. |
| 16 | Omitir por separado documento, correo y celular al solicitar 1 boleta. | Cada intento se rechaza y el mensaje identifica el dato faltante. |
| 17 | Con 4 boletas vigentes para un documento, pedir 1 más cambiando el correo. | Rechazo por superar 4 boletas del mismo documento en el evento. |
| 18 | Reservar dos veces con el mismo documento y cambiar el correo y el celular en la segunda solicitud. | Se crea la segunda reserva y se conservan los datos de contacto de cada solicitud. |
| 19 | Enviar por separado cada fila de formato no válido de la spec, saltando la ayuda del navegador. | Cada intento se rechaza, el mensaje nombra el dato y su formato, y General sigue con 100 cupos. |

## Registro de ejecución

Registrar la fecha, el commit y la configuración utilizados. Por cada escenario o fila de ejemplos, anotar el resultado observado, si cumplió y la evidencia correspondiente. Para los escenarios 9 y 11, conservar el recuento de respuestas y reservas persistidas. Para el escenario 12, registrar la duración y el cupo antes y después.

## Comprobación parcial del núcleo

Con el código de main en 98d512e, Python 3.10.7 y repositorios en memoria, se comprobó el redondeo de medio peso, el descuento aplicado una sola vez mientras la reserva sigue vigente y su recuperación al vencer. También se conservaron los contactos por reserva y se verificaron los rechazos por cantidad inválida, dato faltante, falla del SIA, límite por documento, falta de cupo y llegada a la hora de inicio. En los rechazos no se agregó ninguna reserva.

Las comprobaciones siguientes amplían esta evidencia con la aplicación compuesta y PostgreSQL.

## Comprobación de los escenarios 6 y 16 con la aplicación compuesta

El 4 de diciembre de 2026 se ejecutaron las solicitudes contra la aplicación ASGI de 98d512e, con Python 3.10.7 y PostgreSQL 18 local en el puerto 5433, usando datos ficticios.

| Escenario | Resultado observado |
|---|---|
| 6 | Las cantidades 0, -1 y 5 devolvieron HTTP 400 y el mensaje de cantidad permitida entre 1 y 4. |
| 16 | Omitir por separado documento, correo y celular devolvió HTTP 400 e identificó el campo omitido en cada respuesta. |

La consulta a PostgreSQL devolvió 0 reservas de demo-concierto antes y después de las seis solicitudes. Queda pendiente comprobar el cupo del escenario 6 y ejecutar los demás escenarios de punta a punta.

## Comprobación adicional de rechazos y cupo

Con la misma aplicación ASGI y base local, se fijó el reloj de demostración al 10 de diciembre de 2026 a las 10:00, hora de Colombia.

| Escenario | Resultado observado |
|---|---|
| 6 | Se repitieron los tres rechazos y la cartelera confirmó 100 cupos en General. |
| 10 | Solicitar dos boletas con un solo cupo en Preferencial devolvió HTTP 400 por falta de cupo. La cartelera siguió mostrando un cupo. |
| 14 | Los eventos en borrador y cancelado devolvieron HTTP 400 e indicaron que no estaban a la venta. |
| 15 | El SIA simulado registró la falta de respuesta a los cinco segundos. La solicitud devolvió HTTP 400 con el mensaje para reintentar en 5,03 s y General conservó sus 100 cupos. |
| 17 | Cambiar el correo con el mismo documento y cuatro boletas vigentes devolvió HTTP 400 por superar el límite por evento. |

Los recuentos de reservas por evento en PostgreSQL coincidieron antes y después de las ocho solicitudes.

## Reserva exitosa y recuperación de cupo

El 4 de diciembre de 2026 se ejecutó el flujo con solicitudes HTTP en proceso mediante ASGI, PostgreSQL 18 local y datos ficticios. El código de aplicación fue 98d512e y se usó Python 3.10.7.

| Escenario | Resultado observado |
|---|---|
| 1 | A las 10:00, la solicitud de cuatro boletas General devolvió HTTP 200. PostgreSQL confirmó la reserva vigente por 160000 pesos con vencimiento a las 10:10. La cartelera pasó de 100 a 96 cupos. |
| 12, intervalo equivalente | A las 10:10, la solicitud de dos boletas devolvió HTTP 200 y dejó 98 cupos. A las 10:19:59 seguían en 98. Al adelantar a las 10:20, la cartelera mostró 100. El avance y la última consulta tardaron 0,016 s en proceso, sin modificar archivos de aplicación. |

El escenario 12 se ejecutó diez minutos después de la hora de la especificación para aprovechar el mismo reloj. La medición corresponde a la petición de avance y la consulta en ASGI. La ejecución en navegador y la actualización periódica del estado quedan fuera de esta comprobación.

## Descuentos y redondeo

Se usó la aplicación ASGI del commit 98d512e con PostgreSQL local, SIA simulado y reloj controlable. Los casos 4 y 5 se ejecutaron a las 10:00. Para separar los demás ejemplos de las reservas previas se usaron las 10:30, 10:40 y 10:50.

| Escenario | Resultado observado |
|---|---|
| 2 | Estudiante en General: 20000 por una boleta y 100000 por tres. Egresado en Preferencial: 56000 por una y 136000 por dos. Estudiante y egresado: 60000 por dos en General. Público general: 80000 por una en Preferencial. |
| 3 | En Palco, con precio de 33333 pesos, el egresado pagaría 23333 y el estudiante 16667. |
| 4 | Con un descuento vigente en el evento, la nueva boleta de General quedó a tarifa completa, por 40000. |
| 5 | Con el descuento anterior vencido, la nueva boleta de General quedó en 20000. |

Las diez solicitudes devolvieron HTTP 200 y una reserva vigente. PostgreSQL confirmó la cantidad, el valor y si se había aplicado el descuento en cada registro.

## Límites, concurrencia y contactos

Validación con la aplicación ASGI del commit 98d512e y PostgreSQL local. Se usaron documentos ficticios y las 11:10 para los escenarios de concurrencia.

| Escenario | Resultado observado |
|---|---|
| 7 | Una solicitud aceptada y tres rechazadas. Solo se aceptó la combinación de dos boletas pagadas, una vigente y una solicitada. |
| 8 | Con cuatro boletas ya vencidas, la nueva solicitud de cuatro se aceptó. |
| 9 | Dos solicitudes simultáneas de tres boletas con el mismo documento, en General y Preferencial. Una obtuvo HTTP 200 y la otra HTTP 400 por el límite. PostgreSQL registró una reserva nueva de tres boletas. |
| 11 | Veinte solicitudes simultáneas por cinco cupos en Preferencial. Cinco obtuvieron HTTP 200 y quince HTTP 400 por falta de cupo. PostgreSQL registró 20 de 20 boletas ocupadas al sumar las 15 pagadas iniciales y las cinco nuevas. |
| 13 | HTTP 200 a las 18:59:59 y HTTP 400 a las 19:00:00. PostgreSQL confirmó que el rechazo no creó una reserva. |
| 18 | Las dos solicitudes con el mismo documento obtuvieron HTTP 200. PostgreSQL conservó el correo y el celular de cada una. |

## Reejecución parcial con Python 3.12

Se probó el commit f396520 con Python 3.12.10, PostgreSQL 18.0 y las dependencias del repositorio. Las solicitudes HTTP llegaron a Uvicorn en loopback. Se usaron datos ficticios en un esquema temporal de PostgreSQL.

- Escenario 1. Cuatro boletas por 160000 pesos con vencimiento a las 10:10. La cartelera bajó de 100 a 96 cupos.
- Escenario 11. Veinte peticiones simultáneas por cinco cupos devolvieron cinco HTTP 200 y quince HTTP 400. La base confirmó 20 boletas ocupadas contando las 15 pagadas iniciales.
- Comprobación complementaria del vencimiento. Con la reserva de cuatro boletas del escenario 1, la cartelera mostró 96 cupos a las 10:09:59 y 100 a las 10:10. El avance del reloj y la consulta tardaron 0,062 s por HTTP local. La ronda final, documentada más abajo, repitió el escenario de dos boletas y los demás escenarios pendientes.

### Rechazos con Python 3.12

En el mismo commit f396520, con Python 3.12.10, Uvicorn y PostgreSQL 18.0 en un esquema temporal nuevo, se repitieron los escenarios 6, 10, 14, 15, 16 y 17. Las once solicitudes devolvieron HTTP 400 y el mensaje esperado para cantidades inválidas, falta de cupo, evento fuera de venta, falta de respuesta del SIA, datos faltantes o límite por documento.

La solicitud por falta de respuesta del SIA tardó 5,016 s. General conservó sus 100 cupos, Preferencial conservó su único cupo en el evento de prueba y PostgreSQL mantuvo las 21 reservas iniciales.

### Escenarios restantes con Python 3.12

Se completó la ejecución de los 18 escenarios en el commit f396520 con Python 3.12.10, Uvicorn por HTTP local y PostgreSQL 18.0. Esta última ronda comenzó con un esquema temporal nuevo. En los ejemplos de descuentos se usaron también las 10:20 y las 10:30 para separar las reservas previas.

| Escenario | Resultado observado |
|---|---|
| 2 y 3 | Los seis totales de clasificación fueron 20000, 100000, 56000, 136000, 60000 y 80000 pesos. En Palco se guardaron 23333 para egresado y 16667 para estudiante. |
| 4 y 5 | Con descuento anterior vigente se guardaron 40000 pesos. Con el descuento anterior vencido se guardaron 20000. |
| 7 y 8 | Solo se aceptó la combinación de dos pagadas, una vigente y una solicitada. La solicitud de cuatro boletas con cuatro previas vencidas también fue aceptada. |
| 9 | Dos peticiones simultáneas por tres boletas en distintas localidades con el mismo documento produjeron un HTTP 200 y un HTTP 400 por el límite. PostgreSQL confirmó una reserva y tres boletas. |
| 12 | Una reserva de dos boletas a las 10:00 dejó 98 cupos. A las 10:09:59 seguían en 98 y a las 10:10 volvieron a 100. El avance y la consulta tomaron 0,062 s por HTTP, con cero archivos de aplicación modificados. |
| 13 | HTTP 200 a las 18:59:59 y HTTP 400 a las 19:00:00. PostgreSQL confirmó que no se creó una reserva para la solicitud rechazada. |
| 18 | Dos solicitudes con el mismo documento devolvieron HTTP 200 y PostgreSQL conservó el correo y el celular de cada reserva. |

## Comprobación del escenario 19

El 8 de diciembre de 2026 se enviaron las siete filas de la spec directamente por HTTP a `/reserva`, sin pasar por la ayuda del navegador. Se usó Python 3.12.5, Uvicorn local, PostgreSQL 18 en el puerto 5433, los datos de `cargar_demostracion.py` y el reloj controlable en 2026-12-10 10:00, sobre `demo-concierto` / General con los demás datos válidos.

| Dato | Valor enviado | Resultado observado |
|---|---|---|
| documento | `10530A0111`, `1234` y `1234567890123` | HTTP 400 con «Formato no válido: documento (solo números, entre 5 y 12).» |
| correo | `comprador@example` y `comprador example.com` | HTTP 400 con «Formato no válido: correo (como nombre@dominio.com).» |
| celular | `2000000000` y `300000000` | HTTP 400 con «Formato no válido: celular (10 dígitos que empiezan por 3).» |

General tenía 100 cupos antes y después de los siete rechazos. Una solicitud con documento `1053000111`, correo `comprador@example.com` y celular `3000000000` devolvió HTTP 200 con la reserva registrada, y el cupo bajó a 99.

Revisión de #309: con la versión de main anterior a T-38 se creó una reserva vigente con el documento `PE-4521987`. Con esta rama, el formulario de pago no aplica reglas de formato y esa reserva se pagó con su documento exacto («Pago aprobado»). Una reserva nueva con `10530A0111` devolvió HTTP 400 con «Formato no válido: documento (solo números, entre 5 y 12).». Los campos de la reserva ya no cambian el dato al escribir: conservan `inputmode="numeric"` y `pattern`.
