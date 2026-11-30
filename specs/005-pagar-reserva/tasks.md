# Tareas: 005 Pagar reserva

- [ ] T-01 Definir el estado del pago
      Archivos: `src/hexagono/dominio/estado_pago.py`
      Escenarios: 1, 3, 4, 6, 11
      Depende de: ninguna
      Estimación: 0.25 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-02 Representar el pago y su referencia
      Archivos: `src/hexagono/dominio/pago.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-01
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-03 Definir el DTO de solicitud de pago
      Archivos: `src/hexagono/puertos/entrada/solicitud_pago.py`
      Escenarios: 1, 4, 10
      Depende de: ninguna
      Estimación: 0.25 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-04 Definir el DTO de resultado del pago
      Archivos: `src/hexagono/puertos/entrada/resultado_pago.py`
      Escenarios: 1–4, 7, 8, 11–13
      Depende de: ninguna
      Estimación: 0.25 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-05 Definir el error del núcleo para intentos inválidos
      Archivos: `src/hexagono/errores/error_pago.py`
      Escenarios: 4, 5, 7–10
      Depende de: ninguna
      Estimación: 0.25 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-06 Validar documento, vigencia, cierre de venta y estado de la reserva
      Archivos: `src/hexagono/dominio/regla_reserva_pagable.py`
      Escenarios: 6–10
      Depende de: T-01, T-02
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-07 Bloquear un segundo intento mientras haya un pago pendiente
      Archivos: `src/hexagono/dominio/regla_pago_pendiente_unico.py`
      Escenarios: 4, 5
      Depende de: T-01, T-02
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-08 Definir el puerto de salida PasarelaPago
      Archivos: `src/hexagono/puertos/salida/pasarela_pago.py`
      Escenarios: 1–3, 5, 11–13
      Depende de: T-01, T-02
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-09 Definir el puerto de salida RepositorioPagos
      Archivos: `src/hexagono/puertos/salida/repositorio_pagos.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-02
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-10 Definir el puerto de entrada PagarReserva
      Archivos: `src/hexagono/puertos/entrada/pagar_reserva.py`
      Escenarios: 1–13
      Depende de: T-03, T-04
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-11 Orquestar el pago fuera de la transacción y aplicar el resultado
      Archivos: `src/hexagono/aplicacion/servicio_pagar_reserva.py`
      Escenarios: 1–13
      Depende de: T-02, T-05, T-06, T-07, T-08, T-09, T-10
      Estimación: 1.25 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-12 Agregar la tabla de pagos y el índice único parcial al esquema
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1–6, 9, 11
      Depende de: T-09
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-13 Leer y guardar pagos en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_pagos_postgresql.py`
      Escenarios: 1–6, 9, 11
      Depende de: T-09, T-12
      Estimación: 1 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-14 Simular una pasarela que responde al cobrar
      Archivos: `src/adaptadores/salida/pagos/pasarela_inmediata.py`
      Escenarios: 1, 2, 5, 7, 8, 12
      Depende de: T-08
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-15 Simular una pasarela que confirma después
      Archivos: `src/adaptadores/salida/pagos/pasarela_diferida.py`
      Escenarios: 3, 4, 12, 13
      Depende de: T-08
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-16 Enrutar el cobro con la pasarela activa
      Archivos: `src/adaptadores/salida/pagos/enrutador_pasarelas.py`
      Escenarios: 1–3, 12, 13
      Depende de: T-08, T-14, T-15
      Estimación: 1 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-17 Traducir la falta de respuesta de la pasarela a pago pendiente
      Archivos: `src/adaptadores/salida/pagos/pasarela_con_tiempo.py`
      Escenarios: 11
      Depende de: T-08, T-14, T-15
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-18 Cargar y validar `PASARELAS` y `PASARELA_ACTIVA`
      Archivos: `src/configuracion/adaptadores.py`
      Escenarios: 12, 13
      Depende de: T-08, T-16
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-19 Crear la plantilla del formulario y del resultado de pago
      Archivos: `src/adaptadores/entrada/web/plantillas/pago.html`
      Escenarios: 1, 3, 4, 7, 8, 10, 11
      Depende de: ninguna
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-20 Conectar el formulario al caso de uso y presentar sus rechazos
      Archivos: `src/adaptadores/entrada/web/pago.py`
      Escenarios: 1–4, 7–12
      Depende de: T-05, T-10, T-19
      Estimación: 1 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-21 Cargar una reserva vigente de demostración para pagar
      Archivos: `src/datos/cargar_demostracion.py`
      Escenarios: 1–13
      Depende de: T-12
      Estimación: 0.5 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-22 Mostrar el mensaje de espera cuando el pago queda pendiente
      Archivos: `src/adaptadores/entrada/web/estado_pago.py`
      Escenarios: 3, 6, 11
      Depende de: T-04, T-19
      Estimación: 0.25 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-23 Componer el servicio, la pasarela y la web en `main.py`
      Archivos: `src/main.py`
      Escenarios: 1–13
      Depende de: T-11, T-13, T-16, T-18, T-20, T-21
      Estimación: 0.75 h
      Responsable: jesucr1st0
      Iteración: 1

- [ ] T-24 Verificar la regla de dependencia y el uso exclusivo del puerto Reloj
      Archivos: `docs/vistas/03-desarrollo.md` (comprobación)
      Escenarios: 6, 7, 8
      Depende de: T-11
      Estimación: 0.25 h
      Responsable: SotoCarlos12
      Iteración: 1

- [ ] T-25 Documentar y ejecutar la validación manual de CU-05
      Archivos: `specs/005-pagar-reserva/validacion.md`
      Escenarios: 1–13
      Depende de: T-21, T-23, T-24
      Estimación: 1.5 h
      Responsable: SotoCarlos12
      Iteración: 1
