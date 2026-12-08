# language: es
# Traza: CU-09, ESC-06, EAC-02, EAC-06, OB-04, S-07, S-09, S-16, ADR-005, ADR-006, ADR-008, ADR-009, ADR-010, DT-05.
# Fuentes: docs/drivers.md, docs/vision.md, docs/arquitectura.md, docs/vistas/01-logica.md (ciclos de vida),
# docs/vistas/03-desarrollo.md, specs/006, specs/007 (PR #304), specs/010 (PR #299), specs/012 (PR #300) y la revisión de ESC-06 (PR #248).
# Fuera de esta spec: la aprobación que llega después de cancelar (CU-06, S-07) y el ingreso del organizador (CU-12).
# Qué espera de cada parte (reparto del PR #302):
# - Cambio de estado del evento y acción del organizador (Yahir): escenarios 1 a 4, 7 a 9, 13 y 14.
# - Reembolsos (Jesús): escenarios 1, 5 y 6.
# - Avisos (Carlos): escenarios 1, 5, 10, 11 y 12.
#
# Reglas acordadas con Yahir antes del PR:
# - Las boletas emitidas de una reserva anulada quedan "anuladas"; conservan su código y no se borran.
# - Cancelar exige que el organizador confirme, porque no se puede deshacer; no se pide motivo.
#   En los escenarios, "cancela el evento" incluye esa confirmación (escenario 14).
# - Al cancelar el evento, una reserva vigente o pagada pasa a "anulada". Una reserva vencida sigue "vencida".
#   CU-11 muestra al comprador el estado que conserva su reserva.
# - CU-09 solo avisa a quien tiene una compra pagada. Si un pago pendiente se aprueba después de cancelar,
#   CU-06 solicita el reembolso y avisa al comprador una sola vez (S-07).
# - Se puede cancelar hasta antes de la hora de inicio; desde la hora de inicio se rechaza (mismo límite de CU-04).
# - El aviso de cancelación sigue la regla de reintentos de CU-07: 5 intentos en total y estados
#   "pendiente", "enviada" y "atención manual" (DT-05).
# - La notificación de entrega pendiente de una reserva anulada queda "descartada" y no se reintenta.
# Estado: propuesta para revisión del equipo.

Característica: Cancelar evento
  Como organizador
  quiero cancelar un evento
  para que no se venda más y a cada comprador se le devuelva su dinero y se le avise

  Antecedentes:
    Dado que el organizador ingresó con el usuario "organizador.demo" (CU-12)
    Y que el evento "Concierto de fin de año" inicia el "2026-12-20 19:00" y tiene la localidad "General", aforo 100 y precio 40000
    Y que la fecha y hora actuales son "2026-12-10 10:04"
    Y que todas las horas corresponden a Colombia

  # Escenario 1
  Escenario: Flujo básico: cancelar un evento publicado con una compra pagada
    Dado que el evento está en estado "publicado"
    Y que la reserva de 2 boletas de "General" por 80000, del documento "1053000111" con el correo "comprador@example.com" y el celular "3000000000", está pagada
    Y que su pago "pago-demo-06" se aprobó el "2026-12-10 10:02" y CU-07 emitió sus 2 boletas
    Y que la pasarela que cobró "pago-demo-06" confirma los reembolsos
    Cuando el organizador cancela el evento
    Entonces el evento queda en estado "cancelado" y no aparece en la cartelera
    Y la reserva queda "anulada"
    Y sus 2 boletas quedan "anuladas" y conservan su código
    Y se solicita 1 reembolso de 80000 a la pasarela que cobró "pago-demo-06", con esa misma referencia
    Y el pago queda "reembolsado"
    Y el servicio de mensajería configurado recibe 1 aviso para el contacto de la reserva con el nombre del evento, que fue cancelado, que sus 2 boletas ya no son válidas y que se reembolsan 80000
    Y el organizador ve que el evento quedó cancelado, con 1 reembolso solicitado y 0 reembolsos pendientes

  # Escenario 2
  Esquema del escenario: Flujo alterno: evento sin ventas
    Dado que el evento está en estado "<estado>" y no tiene reservas
    Cuando el organizador cancela el evento
    Entonces el evento queda en estado "cancelado" y no aparece en la cartelera
    Y no se solicita ningún reembolso
    Y el servicio de mensajería no recibe ningún aviso

    Ejemplos:
      | estado    |
      | publicado |
      | borrador  |
    # El ciclo de vida del Evento permite borrador → cancelado (vista lógica); CU-10 descarta así un borrador.

  # Escenario 3
  Escenario: Flujo alterno: reservas vigentes sin pago aprobado
    Dado que el evento está en estado "publicado"
    Y que la reserva de 2 boletas de "General", creada el "2026-12-10 10:00", está vigente y no tiene ningún pago
    Cuando el organizador cancela el evento
    Entonces la reserva queda "anulada"
    Y el comprador ya no puede pagarla (escenario 9 de CU-05)
    Y no se solicita ningún reembolso
    Y el servicio de mensajería no recibe ningún aviso para esa reserva
    # El cupo liberado no se vuelve a ofrecer: un evento cancelado no se reserva (escenario 14 de CU-04).

  # Escenario 4
  Esquema del escenario: Flujo alterno: pago pendiente al cancelar
    Dado que el evento está en estado "publicado"
    Y que la reserva de 2 boletas de "General" se creó el "2026-12-10 10:00" y vence el "2026-12-10 10:10"
    Y que la reserva está "<estado_antes>" con el pago "pago-demo-06" pendiente
    Cuando el organizador cancela el evento a las "2026-12-10 <hora>"
    Entonces la reserva queda "<estado_despues>"
    Y al consultar su reserva en CU-11, el comprador ve "<estado_despues>"
    Y el pago sigue pendiente y no se solicita ningún reembolso, porque la pasarela no ha confirmado el cobro
    Y CU-09 no envía ningún aviso a ese comprador
    Cuando la pasarela confirma después la aprobación de "pago-demo-06"
    Entonces CU-06 solicita el reembolso y avisa al comprador una sola vez
    Y al consultar de nuevo la reserva en CU-11, el comprador sigue viendo "<estado_despues>"

    Ejemplos:
      | estado_antes | hora  | estado_despues |
      | vigente      | 10:04 | anulada        |
      | vencida      | 10:12 | vencida        |

  # Escenario 5
  Escenario: Flujo alterno: reembolso fallido
    Dado que el evento está en estado "publicado" y tiene la compra pagada del escenario 1
    Y que la pasarela que cobró "pago-demo-06" falla al reembolsar
    Cuando el organizador cancela el evento
    Entonces el evento queda "cancelado" y la reserva "anulada": la cancelación no se deshace
    Y el pago queda en "reembolso pendiente", listo para reintento (ADR-010)
    Y el servicio de mensajería recibe 1 aviso que indica que el reembolso de 80000 está en trámite
    Cuando el reembolso se confirma a las "2026-12-10 10:20" tras un reintento
    Entonces el pago queda "reembolsado"
    Y el comprador no recibe un segundo aviso

  # Escenario 6
  Escenario: OB-04: cada compra pagada se reembolsa por su pasarela original
    Dado que el evento está en estado "publicado"
    Y que tiene 2 compras pagadas:
      | referencia   | documento  | boletas | valor | pasarela que cobró              |
      | pago-demo-06 | 1053000111 | 2       | 80000 | la que responde al cobrar       |
      | pago-demo-07 | 1053000222 | 1       | 40000 | la que confirma después         |
    Y que la pasarela activa en la configuración es la que responde al cobrar
    Cuando el organizador cancela el evento
    Entonces se solicitan exactamente 2 reembolsos
    Y "pago-demo-06" se reembolsa por 80000 con la pasarela que responde al cobrar
    Y "pago-demo-07" se reembolsa por 40000 con la pasarela que confirma después, aunque ya no sea la activa
    Y cada reembolso usa la referencia original de su pago (ADR-006)
    Y se envía 1 aviso por reserva, al contacto de esa reserva: 2 avisos en total (S-16)
    # Medida (OB-04): el 100 % de las compras pagadas del evento cancelado tienen reembolso solicitado y aviso al comprador.

  # Escenario 7
  Esquema del escenario: Excepción: el evento no se puede cancelar
    Dado que <situación>
    Cuando el organizador cancela el evento
    Entonces la cancelación se rechaza
    Y el organizador ve que <motivo>
    Y no se anula ninguna reserva, no se solicita ningún reembolso y no se envía ningún aviso

    Ejemplos:
      | situación                                                                    | motivo                       |
      | el evento ya está en estado "cancelado"                                      | el evento ya está cancelado  |
      | el evento está "publicado" y la fecha y hora actuales son "2026-12-20 19:00" | el evento ya inició          |
      | el evento no existe                                                          | el evento no existe          |
    # Desde la hora de inicio no se cancela; un minuto antes sí (escenario 13).
    # Un evento ya cancelado no repite reembolsos ni avisos al cancelarlo de nuevo.

  # Escenario 8
  Esquema del escenario: La cancelación no se cruza con una reserva o un pago en curso (ADR-005)
    Dado que el evento está en estado "publicado"
    Cuando el organizador cancela el evento al mismo tiempo que <acción>
    Entonces el evento queda "cancelado"
    Y <resultado>

    Ejemplos:
      | acción                                                         | resultado                                                                                                    |
      | un comprador reserva 1 boleta de "General"                     | el evento no queda con ninguna reserva vigente: la reserva se rechaza o queda anulada                        |
      | la pasarela confirma la aprobación de "pago-demo-06" pendiente | se solicita exactamente 1 reembolso de 80000, por CU-09 o por CU-06, y no queda ninguna boleta válida        |

  # Escenario 9
  Esquema del escenario: EAC-06: cancelar rechaza el acceso sin sesión
    Dado que el evento está en estado "publicado" y tiene la compra pagada del escenario 1
    Y que nadie ha ingresado como organizador
    Cuando alguien intenta <acción>
    Entonces el acceso se rechaza
    Y se le pide ingresar con su usuario y contraseña
    Y el evento sigue en estado "publicado", la reserva sigue pagada, no se solicita ningún reembolso y no se envía ningún aviso

    Ejemplos:
      | acción                                                   |
      | abrir la cancelación del evento "Concierto de fin de año" |
      | cancelar el evento "Concierto de fin de año"             |
    # Medida de EAC-06: el 100 % de los accesos sin sesión a la cancelación se rechazan (regla del PR #300).

  # Escenario 10
  Escenario: S-09: falla la mensajería al avisar la cancelación
    Dado que el evento tiene la compra pagada del escenario 1
    Y que el servicio de mensajería configurado falla al enviar
    Cuando el organizador cancela el evento
    Entonces el evento queda "cancelado", la reserva "anulada" y el reembolso se solicita igual
    Y el aviso queda "pendiente" con 1 intento registrado, listo para reintento
    # Los reintentos siguen la regla de CU-07 (escenarios 8 y 9): 5 intentos en total; al agotarlos, "atención manual".

  # Escenario 11
  Escenario: La entrega de boletas pendiente de una reserva anulada no se reintenta
    Dado que el evento tiene la compra pagada del escenario 1
    Y que la notificación de entrega de sus 2 boletas está "pendiente" con 1 intento fallido (escenario 7 de CU-07)
    Cuando el organizador cancela el evento
    Entonces esa notificación de entrega queda "descartada" y no se vuelve a reintentar (escenario 12 de CU-07)
    Y el comprador recibe solo el aviso de cancelación

  # Escenario 12
  Escenario: EAC-02: el aviso sale por el servicio de mensajería elegido en la configuración
    Dado que se eligió en la configuración el servicio de mensajería que guarda los mensajes en un archivo y se reinició el sistema
    Y que el evento tiene la compra pagada del escenario 1
    Cuando el organizador cancela el evento
    Entonces el aviso de cancelación queda en el archivo
    Y el cambio de servicio editó 0 archivos de código
    Y el historial de Git muestra 0 archivos del núcleo modificados para avisar por otro servicio

  # Escenario 13
  Escenario: Límite: se puede cancelar hasta antes de la hora de inicio
    Dado que el evento está en estado "publicado" y no tiene reservas
    Y que la fecha y hora actuales son "2026-12-20 18:59"
    Cuando el organizador cancela el evento
    Entonces el evento queda en estado "cancelado"

  # Escenario 14
  Escenario: El organizador no confirma la cancelación
    Dado que el evento está en estado "publicado" y tiene la compra pagada del escenario 1
    Cuando el organizador pide cancelar el evento y no confirma
    Entonces el evento sigue en estado "publicado" y la reserva sigue pagada
    Y no se solicita ningún reembolso y no se envía ningún aviso

  # Regla transversal: se envía un solo aviso de cancelación por reserva pagada; confirmar después un reembolso pendiente no genera otro aviso (igual que CU-06).
  # Regla transversal: cancelar un evento es definitivo; un evento cancelado no se publica (escenario 4 de CU-02) ni se reserva (escenario 14 de CU-04).
