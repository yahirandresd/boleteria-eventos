# Tareas: 005 Pagar reserva

La numeración T-01 a T-25 conserva la trazabilidad con los sub-issues existentes de [CU-05](https://github.com/yahirandresd/boleteria-eventos/issues/6). T-26 y T-27 corresponden al puerto y al servicio mínimo adelantados desde CU-06. T-28 a T-32 completan las piezas compartidas necesarias para aplicar el pago. Las referencias CU-04 remiten a las [tareas de Reserva](../004-reservar-boletas/tasks.md).

Las 32 tareas suman **20,25 h**, frente a las 16 h de la estimación inicial. Las 4,25 h adicionales y los responsables propuestos de las tareas nuevas quedan pendientes del acuerdo de capacidad del equipo antes de aprobar la descomposición y actualizar el backlog.

- [x] T-01 Definir el estado del pago
      Archivos: `src/hexagono/dominio/estado_pago.py`
      Escenarios: 1, 3, 4, 6, 11
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-02 Representar el pago y su referencia
      Archivos: `src/hexagono/dominio/pago.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-01
      Estimación: 0,75 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-28 Agregar la transición a pagada a la reserva
      Archivos: `src/hexagono/dominio/reserva.py`
      Escenarios: 1, 2
      Depende de: CU-04 T-06
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-05 Definir el error del núcleo para intentos inválidos
      Archivos: `src/hexagono/errores/error_pago.py`
      Escenarios: 4, 5, 7–10
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-03 Definir el DTO de solicitud de pago
      Archivos: `src/hexagono/puertos/entrada/solicitud_pago.py`
      Escenarios: 1, 4, 10
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-04 Definir el DTO de resultado del pago
      Archivos: `src/hexagono/puertos/entrada/resultado_pago.py`
      Escenarios: 1–4, 7, 8, 11–13
      Depende de: ninguna
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-08 Definir el puerto de salida PasarelaPago
      Archivos: `src/hexagono/puertos/salida/pasarela_pago.py`
      Escenarios: 1–3, 5, 11–13
      Depende de: T-01, T-02
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-09 Definir el puerto de salida RepositorioPagos
      Archivos: `src/hexagono/puertos/salida/repositorio_pagos.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-02
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-29 Agregar al puerto la actualización del estado de una reserva existente
      Archivos: `src/hexagono/puertos/salida/repositorio_reservas.py`
      Escenarios: 1, 2
      Depende de: T-28, CU-04 T-15
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-30 Incorporar RepositorioPagos al puerto UnidadDeTrabajo
      Archivos: `src/hexagono/puertos/salida/unidad_de_trabajo.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-09, CU-04 T-16
      Estimación: 0,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-10 Definir el puerto de entrada PagarReserva
      Archivos: `src/hexagono/puertos/entrada/pagar_reserva.py`
      Escenarios: 1–13
      Depende de: T-03, T-04
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-26 Definir el puerto de entrada ProcesarResultadoPago
      Archivos: `src/hexagono/puertos/entrada/procesar_resultado_pago.py`, `src/hexagono/puertos/entrada/solicitud_procesar_resultado_pago.py`, `src/hexagono/puertos/entrada/resultado_procesar_pago.py`
      Escenarios: 1, 2, 5
      Depende de: T-01
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-06 Validar documento, vigencia, cierre de venta y estado de la reserva
      Archivos: `src/hexagono/aplicacion/servicio_pagar_reserva.py`
      Escenarios: 6–10
      Depende de: T-05, T-10, CU-04 T-14, CU-04 T-15, CU-04 T-16, CU-04 T-18
      Estimación: 0,75 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [ ] T-07 Bloquear un segundo intento mientras haya un pago pendiente
      Archivos: `src/hexagono/aplicacion/servicio_pagar_reserva.py`
      Escenarios: 4, 5
      Depende de: T-06, T-30
      Nota: el índice único parcial de T-12 protege los intentos concurrentes en la persistencia.
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-27 Aplicar el resultado inmediato de forma idempotente
      Archivos: `src/hexagono/aplicacion/servicio_procesar_resultado_pago.py`
      Escenarios: 1, 2, 5
      Depende de: T-02, T-26, T-28, T-29, T-30, CU-04 T-14, CU-04 T-18
      Estimación: 2 h
      Responsable: `jesucr1st0`
      Iteración: 1
      Nota: con el evento bloqueado, comprueba por referencia si el resultado ya se aplicó. Ante una aprobación comprueba de nuevo la vigencia y la hora de inicio mediante Reloj. Si la reserva venció o el evento inició, conserva el pago pendiente y el estado de la reserva según DT-01.

- [ ] T-11 Orquestar el pago fuera de la transacción y delegar el resultado inmediato
      Archivos: `src/hexagono/aplicacion/servicio_pagar_reserva.py`
      Escenarios: 1–13
      Depende de: T-02, T-06, T-07, T-08, T-09, T-10, T-26, T-30, CU-04 T-19
      Estimación: 1,25 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-12 Agregar la tabla de pagos y el índice único parcial al esquema
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1–6, 9, 11
      Depende de: T-09, CU-04 T-21
      Estimación: 0,75 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-13 Leer y guardar pagos en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_pagos_postgresql.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-05, T-09, T-12
      Nota: traducir a ErrorPago la violación del índice único parcial al intentar guardar un segundo pago pendiente. La unidad de trabajo revierte el intento y la web presenta el rechazo del escenario 5.
      Estimación: 1 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-31 Persistir el cambio de estado de una reserva existente
      Archivos: `src/adaptadores/salida/persistencia/repositorio_reservas_postgresql.py`
      Escenarios: 1, 2
      Depende de: T-29, CU-04 T-23
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-32 Incorporar el repositorio de pagos a la transacción de PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-13, T-30, T-31, CU-04 T-24
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1
      Nota: el repositorio de pagos usa la misma transacción que bloquea el evento y guarda el estado de la reserva.

- [x] T-14 Simular una pasarela que responde al cobrar
      Archivos: `src/adaptadores/salida/pagos/pasarela_inmediata.py`
      Escenarios: 1, 2, 5, 7, 8, 12
      Depende de: T-08
      Estimación: 0,75 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-15 Simular una pasarela que confirma después
      Archivos: `src/adaptadores/salida/pagos/pasarela_diferida.py`
      Escenarios: 3, 4, 12, 13
      Depende de: T-08
      Estimación: 0,75 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-16 Enrutar el cobro con la pasarela activa
      Archivos: `src/adaptadores/salida/pagos/enrutador_pasarelas.py`
      Escenarios: 1–3, 12, 13
      Depende de: T-08, T-14, T-15
      Estimación: 1 h
      Responsable: `yahirandresd`
      Iteración: 1

- [ ] T-17 Traducir la falta de respuesta de la pasarela a pago pendiente
      Archivos: `src/adaptadores/salida/pagos/enrutador_pasarelas.py`
      Escenarios: 11
      Depende de: T-16
      Nota: tratar como pendiente la falta de respuesta en 10 segundos, según el paso 5 del plan.
      Estimación: 0,5 h
      Responsable: `yahirandresd`
      Iteración: 1

- [x] T-21 Cargar una reserva vigente de demostración para pagar
      Archivos: `src/datos/cargar_demostracion.py`
      Escenarios: 1–13
      Depende de: T-12, CU-04 T-30
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [x] T-19 Crear la plantilla del formulario y del resultado de pago
      Archivos: `src/adaptadores/entrada/web/plantillas/pago.html`
      Escenarios: 1, 3, 4, 7, 8, 10, 11
      Depende de: ninguna
      Estimación: 0,75 h
      Responsable: `SotoCarlos12`
      Iteración: 1

- [x] T-20 Conectar el formulario al caso de uso y presentar sus rechazos
      Archivos: `src/adaptadores/entrada/web/pago.py`
      Escenarios: 1–4, 7–12
      Depende de: T-05, T-10, T-19
      Estimación: 1 h
      Responsable: `SotoCarlos12`
      Iteración: 1

- [x] T-22 Mostrar el mensaje de espera cuando el pago queda pendiente
      Archivos: `src/adaptadores/entrada/web/plantillas/pago.html`
      Escenarios: 3, 6, 11
      Depende de: T-04, T-19
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Iteración: 1

- [ ] T-18 Cargar y validar `PASARELAS` y `PASARELA_ACTIVA`
      Archivos: `src/configuracion/adaptadores.py`
      Escenarios: 12, 13
      Depende de: T-08, T-16, CU-04 T-34
      Estimación: 0,5 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [ ] T-23 Componer el servicio, la pasarela y la web en `main.py`
      Archivos: `src/main.py`
      Escenarios: 1–13
      Depende de: T-11, T-17, T-18, T-20, T-21, T-22, T-27, T-32, CU-04 T-35
      Estimación: 0,75 h
      Responsable: `jesucr1st0`
      Iteración: 1

- [ ] T-24 Verificar la regla de dependencia y el uso exclusivo del puerto Reloj
      Archivos: `specs/005-pagar-reserva/validacion.md`
      Escenarios: 6, 7, 8
      Depende de: T-23
      Nota: registrar la evidencia arquitectónica en validacion.md. T-25 completa el mismo archivo con la validación funcional y cierra la descomposición.
      Estimación: 0,25 h
      Responsable: `SotoCarlos12`
      Iteración: 1

- [ ] T-25 Documentar y ejecutar la validación manual de CU-05
      Archivos: `specs/005-pagar-reserva/validacion.md`
      Escenarios: 1–13
      Depende de: T-21, T-23, T-24
      Estimación: 1,5 h
      Responsable: `SotoCarlos12`
      Iteración: 1
