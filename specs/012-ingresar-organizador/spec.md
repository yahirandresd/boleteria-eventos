# language: es
# Traza: CU-12, EAC-06, PA-02, S-01, ADR-008, ADR-009, ADR-011, DT-03, DT-08
# Fuentes: docs/drivers.md (sección 1 y EAC-06), docs/vision.md (S-01), docs/arquitectura.md (DT-03 y DT-08)
#
# Reglas acordadas en la revisión del PR #300:
# - Toda pantalla y toda acción del organizador exige sesión, tanto para ver como para enviar:
#   registrar (CU-01), publicar (CU-02), editar (CU-10) y cancelar (CU-09) eventos, y el reloj de demostración.
# - Hay una sola cuenta de organizador. La crean los datos de demostración (S-01) y administra todos los eventos.
#   No hay registro abierto de organizadores ni recuperación de contraseña (DT-03).
# - Después de ingresar, el organizador siempre llega a la publicación de eventos.
# - La sesión vence 8 horas después del ingreso, aunque el organizador siga activo.
# - Cerrar la sesión la termina en ese navegador. Límite conocido: una copia de la sesión guardada antes del
#   cierre sigue sirviendo hasta su vencimiento.
# - No hay bloqueo tras intentos fallidos.
# - El comprador no ingresa con contraseña (PA-02, ADR-009): CU-12 no cambia nada de lo que hace el comprador.
Característica: Ingresar como organizador
  Como organizador
  quiero ingresar con mi usuario y mi contraseña
  para que solo yo pueda registrar, publicar y administrar los eventos

  Antecedentes:
    Dado que la fecha y hora actuales son "2026-12-10 10:00", hora de Colombia
    Y que los datos de demostración crearon el organizador con usuario "organizador.demo" y contraseña "Demo-Ficticia-2026"
    Y que existe el evento en borrador "Concierto de fin de año" con inicio "2026-12-20 19:00"
    # Usuario y contraseña de ejemplo, ficticios.

  # Escenario 1
  Escenario: Flujo básico: ingreso con usuario y contraseña correctos
    Dado que el organizador no ha ingresado
    Cuando ingresa con el usuario "organizador.demo" y la contraseña "Demo-Ficticia-2026"
    Entonces el organizador queda con una sesión iniciada
    Y llega a la publicación de eventos, donde ve el evento en borrador "Concierto de fin de año"
    Y puede registrar y publicar eventos sin volver a ingresar

  # Escenario 2
  Esquema del escenario: Excepción: usuario o contraseña incorrectos
    Dado que el organizador no ha ingresado
    Cuando intenta ingresar con el usuario "<usuario>" y la contraseña "<contraseña>"
    Entonces el ingreso se rechaza
    Y ve el mensaje "El usuario o la contraseña no son correctos"
    Y no queda con una sesión iniciada

    Ejemplos:
      | usuario          | contraseña         |
      | organizador.otro | Demo-Ficticia-2026 |
      | organizador.demo | Otra-Ficticia-2026 |
      | organizador.demo | demo-ficticia-2026 |
      |                  | Demo-Ficticia-2026 |
      | organizador.demo |                    |
    # El mismo mensaje en todos los casos, para no revelar cuál de los dos datos falló.

  # Escenario 3
  Escenario: Sin bloqueo tras intentos fallidos
    Dado que el organizador intentó ingresar 5 veces seguidas con la contraseña "Otra-Ficticia-2026"
    Cuando ingresa con el usuario "organizador.demo" y la contraseña "Demo-Ficticia-2026"
    Entonces el organizador queda con una sesión iniciada

  # Escenario 4
  Esquema del escenario: EAC-06: registrar y publicar rechazan el acceso sin sesión
    Dado que nadie ha ingresado como organizador
    Cuando alguien intenta <acción>
    Entonces el acceso se rechaza
    Y se le pide ingresar con su usuario y contraseña
    Y <efecto>

    Ejemplos:
      | acción                                                   | efecto                                  |
      | abrir el registro de un evento                           | no ve el formulario de registro         |
      | registrar el evento "Concierto de año nuevo"             | no se guarda ningún evento              |
      | abrir la publicación de eventos                          | no ve los eventos en borrador           |
      | publicar el evento en borrador "Concierto de fin de año" | el evento sigue en estado "borrador"    |
    # Medida de EAC-06: el 100 % de los accesos sin sesión a la administración se rechazan.
    # Esta tabla comprueba las acciones que ya existen y paga DT-08. Editar (CU-10) y cancelar (CU-09)
    # llevan en su propia especificación un escenario igual a este, y se comprueban en su propio validacion.md.

  # Escenario 5
  Esquema del escenario: EAC-06: el reloj de demostración rechaza el acceso sin sesión
    Dado que el reloj controlable está configurado
    Y que nadie ha ingresado como organizador
    Cuando alguien intenta <acción>
    Entonces el acceso se rechaza
    Y se le pide ingresar con su usuario y contraseña
    Y la fecha y hora actuales siguen siendo "2026-12-10 10:00"

    Ejemplos:
      | acción                                      |
      | abrir el reloj de demostración              |
      | adelantar el reloj hasta "2026-12-10 10:15" |
    # Adelantar el reloj vence reservas y cierra ventas para todos (ADR-008).

  # Escenario 6
  Escenario: EAC-06: una sesión que el sistema no otorgó se rechaza
    Dado que nadie ha ingresado como organizador
    Y que alguien presenta una sesión inventada o alterada
    Cuando intenta publicar el evento en borrador "Concierto de fin de año"
    Entonces el acceso se rechaza
    Y se le pide ingresar con su usuario y contraseña
    Y el evento sigue en estado "borrador"

  # Escenario 7
  Esquema del escenario: La sesión vence 8 horas después del ingreso
    Dado que el organizador ingresó a las "2026-12-10 10:00"
    Y que la fecha y hora actuales son "<hora>"
    Cuando publica el evento en borrador "Concierto de fin de año"
    Entonces <resultado>

    Ejemplos:
      | hora             | resultado                                                                                        |
      | 2026-12-10 17:59 | el evento queda en estado "publicado"                                                            |
      | 2026-12-10 18:00 | el acceso se rechaza, se le pide ingresar de nuevo y el evento sigue en estado "borrador"        |

  # Escenario 8
  Escenario: Flujo alterno: cerrar sesión
    Dado que el organizador ingresó con el usuario "organizador.demo"
    Cuando cierra la sesión
    Y desde el mismo navegador intenta registrar un evento
    Entonces el acceso se rechaza
    Y se le pide ingresar de nuevo
    # El cierre termina la sesión en ese navegador; no la invalida en el servidor (ver las reglas acordadas).

  # Escenario 9
  Escenario: El comprador no necesita ingresar
    Dado que nadie ha ingresado como organizador
    Cuando un comprador consulta la cartelera
    Entonces ve los eventos publicados
    Y no se le pide usuario ni contraseña
    # Lo mismo vale para reservar boletas, pagar la reserva y consultar su estado (CU-04, CU-05, CU-11).
