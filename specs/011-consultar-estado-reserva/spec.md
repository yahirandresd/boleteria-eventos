# language: es
# Traza: CU-11, ADR-009, ADR-008, DT-05
# Fuentes: docs/drivers.md, docs/vistas/01-logica.md y docs/arquitectura.md.
Característica: Consultar estado de la reserva
  Como comprador
  quiero consultar mi reserva con su identificador y mi documento
  para saber si mi pago sigue pendiente y ver mis boletas cuando ya estén emitidas

  Antecedentes:
    Dado que la reserva "r-8e14a2" pertenece al comprador con documento "1053000111"
    Y que la reserva apartó 2 boletas y vence a las "2026-12-10 10:10", hora de Colombia

  # Escenario 1
  Escenario: Consultar una reserva vigente con un pago pendiente
    Dado que son las "2026-12-10 10:05" y el pago está en estado "pendiente"
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está vigente y que el pago sigue pendiente
    Y no se muestran boletas emitidas

  # Escenario 2
  Escenario: Consultar una reserva cuyo único intento de pago fue rechazado
    Dado que son las "2026-12-10 10:05" y el único intento de pago fue rechazado
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que el pago fue rechazado y que la reserva sigue vigente hasta las "2026-12-10 10:10"

  # Escenario 3
  Escenario: Consultar una reserva vencida cuyo pago sigue pendiente
    Dado que son las "2026-12-10 10:10" y la pasarela aún no confirmó el pago
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está vencida y que el pago sigue pendiente

  # Escenario 4
  Escenario: Ver las boletas emitidas aunque haya fallado su envío
    Dado que el pago fue aprobado y se emitieron las 2 boletas de la reserva
    Y que el comprador no recibió el aviso por una falla de envío
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está pagada
    Y puede ver las 2 boletas emitidas para esa reserva

  # Escenario 5
  Escenario: Consultar una reserva anulada
    Dado que se canceló el evento y la reserva quedó en estado "anulada"
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está anulada

  # Escenario 6
  Esquema del escenario: Rechazar una consulta sin la identificación de la reserva
    Cuando se consulta la reserva con el identificador "<identificador>" y el documento "<documento>"
    Entonces no se muestra el estado de la reserva, sus pagos ni sus boletas

    Ejemplos:
      | identificador | documento  |
      | inexistente   | 1053000111 |
      | r-8e14a2      | 1053000222 |
      |               | 1053000111 |
      | r-8e14a2      |            |

  # Escenario 7
  Escenario: Consultar una reserva vigente sin intentos de pago
    Dado que son las "2026-12-10 10:05" y el comprador aún no inició el pago de la reserva
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está vigente y que todavía no ha iniciado un pago
    Y no se muestran boletas emitidas

  # Escenario 8
  Escenario: Consultar una reserva con un primer pago rechazado y un reintento pendiente
    Dado que son las "2026-12-10 10:05" y el primer intento de pago fue rechazado
    Y que el comprador volvió a intentar el pago y ese intento quedó pendiente
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está vigente y que el último intento de pago sigue pendiente
    Y no se muestran boletas emitidas

  # Regla: si hubo intentos de pago, la consulta muestra únicamente el estado del intento iniciado más recientemente.

  # Escenario 9
  Escenario: Consultar una reserva con varios intentos de pago y ninguno pendiente
    Dado que un primer intento de pago se inició a las "2026-12-10 10:03" y fue rechazado
    Y que el comprador inició un segundo intento a las "2026-12-10 10:05" y el pago fue aprobado
    Y que ya se emitieron las 2 boletas de esa reserva
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva está pagada y que su último intento de pago fue aprobado
    Y puede ver las 2 boletas emitidas para esa reserva
    Y no se muestra el intento anterior rechazado

  # Escenario 10
  Esquema del escenario: Mostrar el mismo mensaje cuando la identificación no coincide
    Cuando el comprador consulta "<identificador>" con el documento "<documento>"
    Entonces ve el mensaje "No se encontró una reserva con esos datos"
    Y no se muestra el estado de la reserva, sus pagos ni sus boletas

    Ejemplos:
      | identificador | documento  |
      | inexistente   | 1053000111 |
      | r-8e14a2      | 1053000222 |

  # Escenario 11
  Esquema del escenario: Consultar un reembolso por una aprobación tardía
    Dado que la reserva venció a las "2026-12-10 10:10" y solo queda 1 cupo para las 2 boletas solicitadas
    Y que CU-06 recibió la aprobación del último intento a las "2026-12-10 10:11" y solicitó su reembolso
    Y que el pago quedó en estado "<estado_pago>"
    Cuando el comprador consulta "r-8e14a2" con el documento "1053000111"
    Entonces ve que la reserva sigue vencida y que el último intento figura como "<estado_visible>"
    Y no se muestran boletas para esa reserva

    Ejemplos:
      | estado_pago         | estado_visible      |
      | reembolso pendiente | reembolso en trámite |
      | reembolsado         | reembolsado          |
