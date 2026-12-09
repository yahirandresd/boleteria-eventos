# Tareas · CU-11 Consultar estado de la reserva

Base: [especificación](spec.md) y [plan aprobado](plan.md). Responsable: **SotoCarlos12**. Iteración: **2**. Estimación total: **4 h**. Las dependencias de Pago y Emisión se coordinan con los responsables de esos flujos.

- [x] T-01 Definir la solicitud de consulta de reserva (0,25 h)
      Archivos: `src/hexagono/puertos/entrada/solicitud_consulta_reserva.py`
      Escenarios: 1–11. DTO con el identificador de reserva y el documento del comprador.
      Depende de: ninguna.
- [x] T-02 Definir el resultado de la consulta (0,25 h)
      Archivos: `src/hexagono/puertos/entrada/resultado_consulta_reserva.py`
      Escenarios: 1–11. DTO con estados separados de reserva y último pago, vencimiento y datos públicos de las boletas. La salida sin coincidencia no contiene datos de la reserva.
      Depende de: ninguna.
- [x] T-03 Definir el puerto ConsultarReserva (0,25 h)
      Archivos: `src/hexagono/puertos/entrada/consultar_reserva.py`
      Escenarios: 1–11. Puerto ABC con los DTO de solicitud y resultado.
      Depende de: T-01 y T-02.
- [x] T-04 Definir la lectura del último intento de pago (0,25 h)
      Archivos: `src/hexagono/puertos/salida/repositorio_pagos.py`
      Escenarios: 1–3, 7–9 y 11. Consultar el último pago de una reserva, por hora de creación y consecutivo de intento ante empate. Conservar los contratos que usa CU-05.
      Depende de: CU-05 integrado.
- [ ] T-05 Implementar la consulta de estado de la reserva (0,75 h)
      Archivos: `src/hexagono/aplicacion/servicio_consultar_reserva.py`
      Escenarios: 1–11. Verificar el documento antes de leer pagos o boletas. Calcular la vigencia con `Reloj`, conservar el estado de las reservas pagadas o anuladas y presentar el último intento por separado. Leer las boletas emitidas que sigan vigentes sin consultar la mensajería. Rechazar datos ausentes o sin coincidencia con un resultado sin datos privados.
      Depende de: T-03, T-04 y el contrato de lectura de boletas de CU-07.
- [ ] T-06 Consultar el último intento en PostgreSQL (0,5 h)
      Archivos: `src/hexagono/puertos/salida/repositorio_pagos.py`, `src/adaptadores/salida/persistencia/repositorio_pagos_postgresql.py`
      Escenarios: 1–3, 7–9 y 11. Filtrar por reserva y tomar el primer resultado por creación descendente y consecutivo descendente. Verificar el contrato con los datos de Pago y el tratamiento histórico acordado en el plan.
      Depende de: T-04 y del consecutivo persistido en el flujo de Pago ([#346](https://github.com/yahirandresd/boleteria-eventos/issues/346)), incluida la restricción única por reserva y número de intento.
      Integración: T-04 y T-06 son una excepción a integrar cada puerto con su adaptador. T-04 publica la operación sin `@abstractmethod` mientras se incorpora el consecutivo. En T-06, agregar `@abstractmethod` a `obtener_ultimo_intento` e implementar la consulta PostgreSQL en el mismo PR. Verificar que `RepositorioPagosPostgresql` se puede instanciar al arrancar la aplicación.
- [x] T-07 Conectar el formulario a ConsultarReserva (0,25 h)
      Archivos: `src/adaptadores/entrada/web/consulta_reserva.py`
      Escenarios: 1–11. Servir el formulario por GET y recibir identificador y documento por POST. Usar el mismo resultado web para reserva inexistente y documento incorrecto, antes de renderizar información de compra.
      Depende de: T-03 y T-08.
- [x] T-08 Presentar los estados y las boletas de la reserva (0,5 h)
      Archivos: `src/adaptadores/entrada/web/plantillas/consulta_reserva.html`
      Escenarios: 1–11. Mostrar el formulario y los estados aprobados en la especificación, incluido «reembolso en trámite» y «reembolsado». Mostrar el código y el QR de las boletas disponibles. La respuesta sin coincidencia usa el mensaje común y no muestra pagos ni boletas.
      Depende de: T-02 y del formato de boletas de CU-07.
- [ ] T-09 Componer la consulta con el reloj y los repositorios (0,25 h)
      Archivos: `src/main.py`
      Escenarios: 1–11. Montar la ruta del comprador e inyectar la unidad de trabajo y el reloj configurados, con el repositorio de boletas que integra CU-07.
      Depende de: T-05, T-06 y T-07.
- [ ] T-10 Ejecutar y documentar la validación manual (0,75 h)
      Archivos: `specs/011-consultar-estado-reserva/validacion.md`
      Escenarios: 1–11. Comprobar los estados, el vencimiento justo en el límite, los documentos que no coinciden, los dos estados de reembolso y la consulta de boletas tras un fallo de envío. Para el empate, registrar dos intentos con el reloj controlable en la misma hora y verificar la selección por consecutivo. Comprobar que consultar no modifica los datos.
      Depende de: T-09, del registro del consecutivo en Pago y de los escenarios integrados de CU-06, CU-07, CU-08 y CU-09.

## Coordinación con Pago y Emisión

- El registro de intentos del flujo de Pago debe asignar el consecutivo dentro de la transacción, con unicidad por reserva y número. También debe respetar el tratamiento de datos históricos del plan. La implementación se registra en el issue #346, asignado a Carlos; debe coordinarse con Jesús la integración con CU-05 antes de ejecutar T-06 y cerrar T-10.
- La consulta usa las boletas persistidas por CU-07. Coordinar el contrato de lectura y su acceso en la unidad de trabajo antes de integrar el caso.
