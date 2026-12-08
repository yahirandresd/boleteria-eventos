# Tareas: 004 Reservar boletas

- [x] T-01 Representar el estado del evento
      Archivos: `src/hexagono/dominio/estado_evento.py`
      Escenarios: 13, 14
      Depende de: ninguna

- [x] T-02 Representar la localidad y sus datos de venta
      Archivos: `src/hexagono/dominio/localidad.py`
      Escenarios: 1, 10, 11
      Depende de: ninguna

- [x] T-03 Comprobar que el evento esté a la venta
      Archivos: `src/hexagono/dominio/evento.py`
      Escenarios: 1, 13, 14
      Depende de: T-01, T-02

- [x] T-04 Representar el documento y los datos de contacto del comprador
      Archivos: `src/hexagono/dominio/comprador.py`
      Escenarios: 16–18
      Depende de: ninguna

- [x] T-05 Representar el estado de la reserva
      Archivos: `src/hexagono/dominio/estado_reserva.py`
      Escenarios: 1, 5, 7, 8, 12
      Depende de: ninguna

- [x] T-06 Registrar los datos de la reserva y calcular su vigencia
      Archivos: `src/hexagono/dominio/reserva.py`
      Escenarios: 1, 4, 5, 7–12, 17, 18
      Depende de: T-02, T-03, T-04, T-05

- [x] T-07 Representar el tipo de público informado por el SIA
      Archivos: `src/hexagono/dominio/tipo_publico.py`
      Escenarios: 1–3
      Depende de: ninguna

- [x] T-08 Calcular la tarifa de una boleta con redondeo al peso
      Archivos: `src/hexagono/dominio/tarifa.py`
      Escenarios: 1–5
      Depende de: T-07

- [x] T-09 Definir el error del núcleo para fallas del SIA
      Archivos: `src/hexagono/errores/error_consulta_sia.py`
      Escenarios: 15
      Depende de: ninguna

- [x] T-10 Definir el rechazo de una solicitud de reserva
      Archivos: `src/hexagono/errores/error_reserva.py`
      Escenarios: 6, 7, 9, 10, 13, 14, 16, 17
      Depende de: ninguna

- [x] T-11 Definir el DTO de solicitud
      Archivos: `src/hexagono/puertos/entrada/solicitud_reserva.py`
      Escenarios: 1, 6, 16–18
      Depende de: ninguna

- [x] T-12 Definir el DTO de resultado
      Archivos: `src/hexagono/puertos/entrada/resultado_reserva.py`
      Escenarios: 1–5, 18
      Depende de: ninguna

- [x] T-13 Definir el puerto de entrada ReservarBoletas
      Archivos: `src/hexagono/puertos/entrada/reservar_boletas.py`
      Escenarios: 1–18
      Depende de: T-11, T-12

- [x] T-14 Definir el puerto para leer y bloquear el evento
      Archivos: `src/hexagono/puertos/salida/repositorio_eventos.py`
      Escenarios: 9, 11, 13, 14
      Depende de: T-03

- [x] T-15 Definir el puerto para consultar y guardar reservas
      Archivos: `src/hexagono/puertos/salida/repositorio_reservas.py`
      Escenarios: 1, 4, 5, 7–12, 17, 18
      Depende de: T-06

- [x] T-16 Definir el puerto UnidadDeTrabajo
      Archivos: `src/hexagono/puertos/salida/unidad_de_trabajo.py`
      Escenarios: 1, 9–11
      Depende de: T-14, T-15

- [x] T-17 Definir el puerto ConsultaSia
      Archivos: `src/hexagono/puertos/salida/consulta_sia.py`
      Escenarios: 1–5, 15
      Depende de: T-07, T-09

- [x] T-18 Definir el puerto Reloj
      Archivos: `src/hexagono/puertos/salida/reloj.py`
      Escenarios: 1, 5, 8, 12, 13
      Depende de: ninguna

- [x] T-19 Definir el puerto GeneradorCodigos
      Archivos: `src/hexagono/puertos/salida/generador_codigos.py`
      Escenarios: 1, 18
      Depende de: ninguna

- [x] T-20 Orquestar la reserva y proteger el cupo, el límite y el descuento por documento
      Archivos: `src/hexagono/aplicacion/servicio_reservar_boletas.py`
      Escenarios: 1–18
      Depende de: T-06, T-08, T-09, T-10, T-13, T-16, T-17, T-18, T-19

- [x] T-21 Definir el esquema SQL para eventos, localidades y reservas
      Archivos: `src/datos/esquema.sql`
      Escenarios: 1, 7, 9, 11, 18
      Depende de: ninguna

- [x] T-22 Leer y bloquear el evento en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_eventos_postgresql.py`
      Escenarios: 9, 11, 13, 14
      Depende de: T-14, T-21

- [x] T-23 Consultar y guardar reservas en PostgreSQL
      Archivos: `src/adaptadores/salida/persistencia/repositorio_reservas_postgresql.py`
      Escenarios: 1, 4, 5, 7–12, 17, 18
      Depende de: T-15, T-21

- [x] T-24 Confirmar o revertir la transacción de los repositorios
      Archivos: `src/adaptadores/salida/persistencia/unidad_de_trabajo_postgresql.py`
      Escenarios: 1, 9–11
      Depende de: T-16, T-22, T-23

- [x] T-25 Simular la clasificación y traducir el tiempo de espera en error
      Archivos: `src/adaptadores/salida/sia/sia_simulado.py`
      Escenarios: 1–5, 15
      Depende de: T-17

- [x] T-26 Cargar las clasificaciones ficticias del SIA
      Archivos: `src/adaptadores/salida/sia/datos_sia.json`
      Escenarios: 1–5
      Depende de: T-25

- [x] T-27 Obtener la hora de Colombia mediante el reloj de sistema
      Archivos: `src/adaptadores/salida/reloj/reloj_sistema.py`
      Escenarios: 1, 12, 13
      Depende de: T-18

- [x] T-28 Implementar el reloj controlable de demostración
      Archivos: `src/adaptadores/salida/reloj/reloj_controlable.py`
      Escenarios: 12, 13
      Depende de: T-18

- [x] T-29 Generar el identificador aleatorio de reserva
      Archivos: `src/adaptadores/salida/codigos/generador_codigos_seguro.py`
      Escenarios: 1, 18
      Depende de: T-19

- [x] T-30 Cargar el evento y los compradores ficticios de demostración
      Archivos: `src/datos/cargar_demostracion.py`
      Escenarios: 1–18
      Depende de: T-21, T-26

- [x] T-31 Crear la plantilla del formulario y del resultado de reserva
      Archivos: `src/adaptadores/entrada/web/plantillas/reserva.html`
      Escenarios: 1, 6, 10, 13–16, 18
      Depende de: ninguna

- [x] T-32 Conectar el formulario al caso de uso y presentar sus rechazos
      Archivos: `src/adaptadores/entrada/web/reserva.py`
      Escenarios: 1–18
      Depende de: T-13, T-20, T-31

- [x] T-33 Exponer el avance del reloj en la pantalla de demostración
      Archivos: `src/adaptadores/entrada/web/demostracion.py`
      Escenarios: 12, 13
      Depende de: T-28

- [x] T-34 Cargar y validar adaptadores por configuración
      Archivos: `src/configuracion/adaptadores.py`
      Escenarios: 1, 12, 13, 15
      Depende de: T-24, T-25, T-27, T-28, T-29

- [x] T-35 Componer la web y habilitar el avance solo con RelojControlable
      Archivos: `src/main.py`
      Escenarios: 1–18
      Depende de: T-20, T-30, T-32, T-33, T-34

- [x] T-36 Documentar y ejecutar la validación manual de CU-04
      Archivos: `specs/004-reservar-boletas/validacion.md`
      Escenarios: 1–18
      Depende de: T-30, T-35

- [x] T-37 Crear la plantilla del reloj de demostración
      Archivos: `src/adaptadores/entrada/web/plantillas/reloj_demostracion.html`
      Escenarios: 12, 13
      Depende de: T-33

- [x] T-38 Validar el formato del documento, el correo y el celular del comprador
      Archivos: `src/hexagono/aplicacion/servicio_reservar_boletas.py`, `src/adaptadores/entrada/web/plantillas/reserva.html`, `src/adaptadores/entrada/web/plantillas/pago.html`, `specs/004-reservar-boletas/validacion.md`
      Escenarios: 19
      Depende de: T-20, T-31
