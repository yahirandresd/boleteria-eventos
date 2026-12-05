# Validación: 005 Pagar reserva

- Fecha de comprobación en Colombia · 5 de diciembre de 2026.
- Código de Pago verificado · `f1a5f71`.
- Alcance · CU-05 de la iteración 1. La confirmación posterior, el reembolso y la emisión de boletas corresponden a sus propios casos de uso.

## Validación funcional

Pendiente de registrar la ejecución de los 13 escenarios en T-25.

## Validación arquitectónica

- **Regla de dependencia · Cumple.** Revisé los imports de todos los archivos Python de `src/hexagono/` con el analizador sintáctico de Python 3.12. Todos apuntan al núcleo o a la biblioteca estándar. Los servicios de [Pago](../../src/hexagono/aplicacion/servicio_pagar_reserva.py) y [resultado inmediato](../../src/hexagono/aplicacion/servicio_procesar_resultado_pago.py) reciben los puertos que necesitan.
- **Uso de `Reloj` · Cumple.** En los escenarios 6–8, `PagarReserva` consulta `Reloj.ahora()` al comprobar vigencia y cierre, y `ProcesarResultadoPago` consulta el mismo puerto antes de aplicar la respuesta. [VencerReservas](../../src/hexagono/aplicacion/servicio_vencer_reservas.py) también consulta el puerto. [main.py](../../src/main.py) inyecta el mismo reloj en esos servicios y conecta la pantalla de demostración al reloj configurado. El núcleo carece de llamadas directas a la hora del sistema.
- **ADR-001, ADR-002 y ADR-003.** [pago.py](../../src/adaptadores/entrada/web/pago.py) usa FastAPI e invoca el puerto de entrada. [pago.html](../../src/adaptadores/entrada/web/plantillas/pago.html) presenta el DTO y los errores con Jinja2.
- **ADR-004 y ADR-005.** [esquema.sql](../../src/datos/esquema.sql) define PostgreSQL y el índice único parcial de pagos pendientes. El servicio confirma el intento pendiente antes del cobro. El procesador de resultados bloquea el evento dentro de otra unidad de trabajo y persiste el pago y el estado de la reserva.
- **ADR-006 y ADR-007.** [EnrutadorPasarelas](../../src/adaptadores/salida/pagos/enrutador_pasarelas.py) y [la configuración](../../src/configuracion/adaptadores.py) seleccionan la pasarela fuera del núcleo. El servicio genera referencias por `GeneradorCodigos` y aplica resultados inmediatos mediante `ProcesarResultadoPago`.
- **ADR-008 y ADR-009.** La vigencia y el cierre usan `Reloj`. El servicio admite el pago cuando el documento de la solicitud corresponde al comprador de la reserva.
- **ADR-010 y ADR-011.** La web convierte `ErrorPago` en un mensaje al comprador. [El esquema](../../src/datos/esquema.sql) y [el cargador de demostración](../../src/datos/cargar_demostracion.py) permiten reproducir los datos en una base temporal.
- **Convenciones de AGENTS.md.** La revisión se hizo con Python 3.12. La entrada y la salida son DTO `dataclass`. El valor del pago proviene de la reserva y usa pesos enteros.
