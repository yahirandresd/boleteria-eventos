# Validación manual de CU-11 · Consultar estado de la reserva

Estado: **evidencia de la rama candidata y de la repetición en main**. Primera ejecución: Se usó el commit `9196a2d` del [PR #522](https://github.com/yahirandresd/boleteria-eventos/pull/522), PostgreSQL 18.4 temporal y Python 3.12.16 con las dependencias del proyecto.

Se inició FastAPI con la composición de esa rama y se consultó por HTTP. Se suspendieron las tareas periódicas durante esta ejecución para comparar las filas antes y después sin interferencia. Los estados de partida se cargaron con datos ficticios. Para 8 y 9, ambos intentos tuvieron la misma hora de creación y el segundo tuvo un consecutivo mayor y un identificador que ordenaba antes que el primero. Los estados de reembolso de 11 se prepararon directamente en la base.

| Escenario | Resultado observado |
|---|---|
| 1 | Reserva vigente y pago pendiente. Sin boletas. |
| 2 | Reserva vigente, pago rechazado y vencimiento a las 10:10 de Colombia. |
| 3 | A las 10:10 exactas, la pantalla mostró la reserva vencida y el pago pendiente. La fila de la reserva conservó su estado previo. |
| 4 | Reserva pagada y dos boletas visibles. Los códigos y los QR mostrados coincidieron con los persistidos. Se comprobó con un aviso pendiente tras un fallo y con un aviso en atención manual tras cinco fallos. |
| 5 | Reserva anulada y sin boletas visibles. |
| 6 y 10 | Reserva inexistente, documento incorrecto y ambos casos de datos faltantes produjeron el mismo HTML de rechazo sin mostrar datos de la reserva. |
| 7 | Reserva vigente, sin intentos de pago y sin boletas. |
| 8 | Con dos intentos empatados en hora, se mostró solo el segundo, pendiente. |
| 9 | Con dos intentos empatados en hora, se mostró solo el segundo, aprobado, y las dos boletas correspondientes. |
| 11 | En las dos variantes se mostró la reserva vencida sin boletas. El último pago se mostró como «Reembolso en trámite» o «reembolsado», según el caso. |

El formulario inicial respondió y las 15 consultas coincidieron con lo esperado. Las filas de reservas, pagos, boletas y notificaciones coincidieron antes y después de consultar.

Para la comprobación compartida de CU-07 (escenarios 7 y 9), se usó el servicio real de avisos con `MensajeriaArchivo` y `MENSAJERIA_FALLA=si`. En la primera reserva el aviso quedó `pendiente` con 1 intento. En la segunda quedó `atencion_manual` con 5 intentos. No se escribió ningún mensaje y CU-11 presentó las dos boletas de cada reserva.

## Repetición en main

En el commit `737d972` de `main`, con Python 3.12.16 y PostgreSQL 18.4 aislado, se verificó el formulario y se repitieron las 15 variantes por HTTP. Se detuvieron las tareas automáticas durante la observación para comparar las filas antes y después. Las consultas conservaron las filas de reservas, pagos, boletas y notificaciones.

Para los escenarios 7 y 9 de CU-07, se partió de dos reservas con pagos pendientes y se enviaron dos confirmaciones reales a `POST /confirmaciones-pago`. Ambas devolvieron HTTP 204, completaron su solicitud de emisión y crearon dos boletas. Con `MensajeriaArchivo` y `MENSAJERIA_FALLA=si`, la primera entrega quedó `pendiente` con 1 intento y la segunda llegó a `atencion_manual` con 5 después de invocar cuatro reintentos del servicio. El archivo de mensajería no se creó. En las dos reservas, `POST /consulta-reserva` devolvió los dos códigos y el Base64 de los QR tal como quedaron en PostgreSQL.

El resto de los antecedentes, incluidos los pagos empatados, los reembolsos y la reserva anulada, se cargaron como datos de prueba. La [T-10 #337](https://github.com/yahirandresd/boleteria-eventos/issues/337) sigue abierta para registrar el empate por el flujo de Pago y comprobar los antecedentes restantes desde los flujos integrados, incluida la cancelación web de CU-09.
