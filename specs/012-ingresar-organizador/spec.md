# language: es
# Traza: CU-12, EAC-06, PA-02, S-01, ADR-009, ADR-011, DT-03, DT-08
# Fuentes: docs/drivers.md (sección 1 y EAC-06), docs/vision.md (S-01), docs/arquitectura.md (DT-03 y DT-08)
# La administración es todo lo que hace el organizador: hoy, registrar (CU-01) y publicar (CU-02) eventos;
# en la iteración 2, también editar (CU-10) y cancelar (CU-09) eventos.
# El comprador no ingresa con contraseña (PA-02, ADR-009): CU-12 no cambia nada de lo que hace el comprador.
# No hay recuperación de contraseña (DT-03).
Característica: Ingresar como organizador
  Como organizador
  quiero ingresar con mi usuario y mi contraseña
  para que solo yo pueda registrar, publicar y administrar los eventos

  Antecedentes:
    Dado que los datos de demostración crearon el organizador con usuario "organizador.demo" y contraseña "Demo-Ficticia-2026"
    # Usuario y contraseña de ejemplo, ficticios; la cuenta se crea con los datos de demostración (S-01).
    # No hay registro abierto de organizadores.

  # Escenario 1
  Escenario: Flujo básico: ingreso con usuario y contraseña correctos
    Dado que el organizador no ha ingresado
    Cuando ingresa con el usuario "organizador.demo" y la contraseña "Demo-Ficticia-2026"
    Entonces el organizador queda con una sesión iniciada
    Y puede registrar un evento sin volver a ingresar
    Y puede publicar un evento sin volver a ingresar
    # [NECESITA ACLARACIÓN: Después de ingresar, ¿a dónde llega el organizador: a lo que intentaba hacer antes de que se le pidiera ingresar (por ejemplo, registrar un evento) o siempre a un mismo punto de partida de la administración?]

  # Escenario 2
  Esquema del escenario: Excepción: usuario o contraseña incorrectos
    Dado que el organizador no ha ingresado
    Cuando intenta ingresar con el usuario "<usuario>" y la contraseña "<contraseña>"
    Entonces el ingreso se rechaza
    Y ve el mensaje "El usuario o la contraseña no son correctos"
    Y el mensaje no indica cuál de los dos datos falló
    Y no queda con una sesión iniciada

    Ejemplos:
      | usuario          | contraseña         |
      | organizador.otro | Demo-Ficticia-2026 |
      | organizador.demo | Otra-Ficticia-2026 |
      | organizador.demo | demo-ficticia-2026 |
      |                  | Demo-Ficticia-2026 |
      | organizador.demo |                    |
    # El mismo mensaje en todos los casos, para no revelar si el usuario existe.
    # [NECESITA ACLARACIÓN: ¿El ingreso se bloquea tras varios intentos fallidos seguidos? Los drivers no lo piden. Si se bloquea: ¿tras cuántos intentos, por cuánto tiempo y qué ve el organizador?]

  # Escenario 3
  Esquema del escenario: EAC-06: la administración rechaza el acceso sin sesión
    Dado que nadie ha ingresado como organizador
    Cuando alguien intenta <acción>
    Entonces el acceso se rechaza
    Y se le pide ingresar con su usuario y contraseña
    Y <efecto>

    Ejemplos:
      | acción                                                            | efecto                                    |
      | abrir el registro de un evento                                    | no ve el formulario de registro           |
      | registrar el evento "Concierto de fin de año"                     | no se guarda ningún evento                |
      | abrir la publicación de eventos                                   | no ve los eventos en borrador             |
      | publicar el evento en borrador "Concierto de fin de año"          | el evento sigue en estado "borrador"      |
    # Medida de EAC-06: el 100 % de los accesos sin sesión a la administración se rechazan (0 de 4 ejemplos aceptados).
    # Paga DT-08: en la iteración 1, registrar y publicar funcionaban sin sesión.
    # Editar (CU-10) y cancelar (CU-09) se suman a esta tabla cuando se especifiquen.
    # [NECESITA ACLARACIÓN: ¿La pantalla de demostración que adelanta el reloj (solo existe con el reloj controlable, ADR-008) también es administración y exige sesión?]

  # Escenario 4
  Escenario: EAC-06: una sesión que el sistema no otorgó se rechaza
    Dado que nadie ha ingresado como organizador
    Y que alguien presenta una sesión inventada o alterada
    Cuando intenta publicar el evento en borrador "Concierto de fin de año"
    Entonces el acceso se rechaza
    Y se le pide ingresar con su usuario y contraseña
    Y el evento sigue en estado "borrador"

  # Escenario 5
  Escenario: Flujo alterno: cerrar sesión
    Dado que el organizador ingresó con el usuario "organizador.demo"
    Cuando cierra la sesión
    Entonces ya no tiene una sesión iniciada
    Y si intenta registrar un evento, el acceso se rechaza y se le pide ingresar de nuevo

  # Escenario 6
  Escenario: El comprador no necesita ingresar
    Dado que nadie ha ingresado como organizador
    Cuando un comprador consulta la cartelera
    Entonces ve los eventos publicados
    Y no se le pide usuario ni contraseña
    # Lo mismo vale para reservar boletas, pagar la reserva y consultar su estado (CU-04, CU-05, CU-11).

  # [NECESITA ACLARACIÓN: ¿La sesión vence sola? Si vence, ¿tras cuánto tiempo y desde cuándo se cuenta: desde el ingreso o desde la última acción? Por ejemplo, si el organizador ingresó a las "2026-12-10 10:00", ¿sigue con la sesión iniciada a las "2026-12-10 18:00"? ¿O dura hasta que cierre la sesión o el navegador?]
  # [NECESITA ACLARACIÓN: ¿Los datos de demostración crean una sola cuenta de organizador? Si hubiera varias, ¿cada una administra todos los eventos o solo los que registró?]
