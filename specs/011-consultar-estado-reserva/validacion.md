# Validación manual de CU-11 · Consultar estado de la reserva

Estado: **evidencia sobre la rama candidata**. Se usó el commit `9196a2d` del [PR #522](https://github.com/yahirandresd/boleteria-eventos/pull/522), PostgreSQL 18.4 temporal y Python 3.12.16 con las dependencias del proyecto.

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

La [T-10 #337](https://github.com/yahirandresd/boleteria-eventos/issues/337) queda abierta para comprobar los antecedentes con los flujos integrados y repetir la validación en `main` tras integrar el consecutivo y CU-11.
