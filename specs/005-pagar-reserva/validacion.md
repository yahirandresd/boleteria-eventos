# Validación: 005 Pagar reserva

- Fecha de comprobación en Colombia · 5 de diciembre de 2026.
- Código de Pago verificado · `f1a5f71`.
- Alcance · CU-05 de la iteración 1. La confirmación posterior, el reembolso y la emisión de boletas corresponden a sus propios casos de uso.

## Validación funcional

Se ejecutaron los 13 escenarios de [spec.md](spec.md) con Python 3.12.16, Uvicorn por HTTP local y PostgreSQL 18.4 en una instancia temporal. Apliqué el esquema desde cero, cargué la demostración y preparé reservas independientes para evitar que un escenario alterara el siguiente. Las horas corresponden a Colombia y los datos son ficticios.

El rechazo del primer intento se configuró en el archivo de respuestas de la pasarela inmediata de la copia temporal. Para los escenarios 11 y 13 usé adaptadores simulados temporales que implementan el puerto `PasarelaPago` y se seleccionan por configuración.

| Escenario | Resultado | Evidencia |
|---|---|---|
| 1. Pago aprobado | Cumple | `POST /pago` devolvió HTTP 200 con «Pago aprobado». La consola registró un cobro de 80.000 pesos. PostgreSQL guardó el pago aprobado y la reserva pagada. |
| 2. Rechazo y nuevo intento | Cumple | A las 10:03 el primer intento devolvió HTTP 200 con «Pago rechazado». La reserva siguió vigente hasta las 10:10. A las 10:05 el reintento aprobó y la reserva quedó pagada. PostgreSQL registró ambos intentos en ese orden. |
| 3. Pago pendiente | Cumple | La pasarela diferida devolvió HTTP 200 con el mensaje de espera. En PostgreSQL el pago quedó pendiente y la reserva vigente hasta las 10:10. |
| 4. Intento con un pago pendiente | Cumple | El segundo POST devolvió HTTP 400. PostgreSQL conservó un único intento pendiente para esa reserva. La consola confirmó que la pasarela recibió solo los cobros esperados en la sesión, sin un cobro adicional por el reintento. |
| 5. Dos intentos simultáneos | Cumple | Envié dos POST en paralelo para la misma reserva. Uno devolvió HTTP 200 y el otro HTTP 400. La consola registró exactamente un cobro de 80.000 pesos y PostgreSQL guardó un solo pago aprobado con la reserva pagada. |
| 6. Vencimiento con pago pendiente | Cumple | En Cartelera, General tenía 98 cupos. A las 10:10 volvió a 100 y el pago siguió pendiente en PostgreSQL. La próxima pasada periódica se ocupa de persistir el estado vencido. |
| 7. Pago justo antes y al vencer | Cumple | Con reservas independientes, el pago a las 10:09:59 devolvió HTTP 200 y quedó aprobado. A las 10:10:00 devolvió HTTP 400 y no creó un intento. La demostración duró 0,130 s y no modificó archivos de código. |
| 8. Cierre a la hora de inicio | Cumple | Para una reserva que vencía a las 19:05, el POST a las 19:00 devolvió HTTP 400 con «La venta del evento cerró». No hubo intento persistido ni cobro registrado por la pasarela. |
| 9. Reserva en estado inválido | Cumple | Las tres variantes, pagada, vencida y anulada, devolvieron HTTP 400. No se guardó intento de pago ni se llamó a la pasarela. |
| 10. Documento incorrecto | Cumple | El documento distinto devolvió HTTP 400. La reserva siguió vigente y no hubo intento persistido ni cobro. |
| 11. Pasarela sin respuesta dentro del límite | Cumple | Un adaptador simulado que tarda 12 s produjo HTTP 200 con el mensaje de espera en 10,084 s. PostgreSQL confirmó pago pendiente y reserva vigente hasta las 10:10. |
| 12. Cambio de pasarela por configuración | Cumple | Reinicié Uvicorn con la pasarela diferida activa en `.env`. El pago quedó pendiente y PostgreSQL registró esa pasarela como origen. No cambiaron archivos de código. |
| 13. Integración de otra pasarela | Cumple | Agregué un adaptador simulado en un módulo temporal y lo seleccioné en `.env`. El pago devolvió HTTP 200, quedó aprobado y registró el adaptador nuevo. La comparación de los archivos Python del núcleo confirmó cero cambios. |

## Validación arquitectónica

- **Regla de dependencia · Cumple.** Revisé los imports de todos los archivos Python de `src/hexagono/` con el analizador sintáctico de Python 3.12. Todos apuntan al núcleo o a la biblioteca estándar. Los servicios de [Pago](../../src/hexagono/aplicacion/servicio_pagar_reserva.py) y [resultado inmediato](../../src/hexagono/aplicacion/servicio_procesar_resultado_pago.py) reciben los puertos que necesitan.
- **Uso de `Reloj` · Cumple.** En los escenarios 6–8, `PagarReserva` consulta `Reloj.ahora()` al comprobar vigencia y cierre, y `ProcesarResultadoPago` consulta el mismo puerto antes de aplicar la respuesta. [VencerReservas](../../src/hexagono/aplicacion/servicio_vencer_reservas.py) también consulta el puerto. [main.py](../../src/main.py) inyecta el mismo reloj en esos servicios y conecta la pantalla de demostración al reloj configurado. El núcleo carece de llamadas directas a la hora del sistema.
- **ADR-001, ADR-002 y ADR-003.** [pago.py](../../src/adaptadores/entrada/web/pago.py) usa FastAPI e invoca el puerto de entrada. [pago.html](../../src/adaptadores/entrada/web/plantillas/pago.html) presenta el DTO y los errores con Jinja2.
- **ADR-004 y ADR-005.** [esquema.sql](../../src/datos/esquema.sql) define PostgreSQL y el índice único parcial de pagos pendientes. El servicio confirma el intento pendiente antes del cobro. El procesador de resultados bloquea el evento dentro de otra unidad de trabajo y persiste el pago y el estado de la reserva.
- **ADR-006 y ADR-007.** [EnrutadorPasarelas](../../src/adaptadores/salida/pagos/enrutador_pasarelas.py) y [la configuración](../../src/configuracion/adaptadores.py) seleccionan la pasarela fuera del núcleo. El servicio genera referencias por `GeneradorCodigos` y aplica resultados inmediatos mediante `ProcesarResultadoPago`.
- **ADR-008 y ADR-009.** La vigencia y el cierre usan `Reloj`. El servicio admite el pago cuando el documento de la solicitud corresponde al comprador de la reserva.
- **ADR-010 y ADR-011.** La web convierte `ErrorPago` en un mensaje al comprador. [El esquema](../../src/datos/esquema.sql) y [el cargador de demostración](../../src/datos/cargar_demostracion.py) permiten reproducir los datos en una base temporal.
- **Convenciones de AGENTS.md.** La revisión se hizo con Python 3.12. La entrada y la salida son DTO `dataclass`. El valor del pago proviene de la reserva y usa pesos enteros.
