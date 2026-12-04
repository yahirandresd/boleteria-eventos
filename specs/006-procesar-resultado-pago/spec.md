# language: es
# Traza: CU-06, ESC-03, EAC-04, S-05, S-06, S-07, ADR-006, ADR-008, ADR-010, DT-01.
# Fuentes: docs/drivers.md, docs/vision.md, docs/arquitectura.md y los ADR citados.
# Estado: borrador para revisión del equipo.

Característica: Procesar resultado del pago
  Como comprador con un pago pendiente
  quiero que el sistema aplique el resultado que confirma la pasarela
  para conservar mis boletas si la compra se puede cumplir o recibir aviso del reembolso si no se puede cumplir

  Antecedentes:
    Dado que hay un intento de pago pendiente asociado a una reserva
    Y que la pasarela identifica el pago por su referencia "pago-demo-06"
    Y que la reserva corresponde a 2 boletas de "General" por 80000 pesos del "Concierto de fin de año"
    Y que la reserva se creó el "2026-12-10 10:00" y vence el "2026-12-10 10:10"
    Y que el evento inicia el "2026-12-20 19:00"
    Y que todas las horas corresponden a Colombia

  # Escenario 1
  Escenario: Aprobación con reserva vigente antes del inicio
    Dado que el evento está publicado y todavía no ha iniciado
    Y que la reserva sigue vigente
    Cuando la pasarela confirma que el pago fue aprobado a las "2026-12-10 10:05"
    Entonces el pago queda aprobado y la reserva queda pagada
    Y se emiten 2 boletas mediante CU-07

  # Escenario 2
  Escenario: Aprobación con reserva vencida y compra viable
    Dado que la reserva venció y el evento publicado todavía no ha iniciado
    Y que hay cupo suficiente en la localidad
    Y que la compra respeta el límite de boletas y la regla de descuento
    Cuando la pasarela confirma que el pago fue aprobado a las "2026-12-10 10:11"
    Entonces el pago queda aprobado y la reserva queda pagada
    Y se emiten 2 boletas mediante CU-07

  # Escenario 3
  Esquema del escenario: Aprobación de una compra que ya no se puede cumplir
    Dado que <condición>
    Cuando la pasarela confirma que el pago fue aprobado a las "<confirmacion>"
    Entonces se solicita el reembolso por el medio de pago original
    Y se avisa al comprador
    Y el comprador no recibe boletas por ese pago

    Ejemplos:
      | condición | confirmacion |
      | la reserva venció y la localidad ya no tiene cupo suficiente | 2026-12-10 10:11 |
      | el evento ya inició | 2026-12-20 19:00 |
      | el evento fue cancelado | 2026-12-10 10:11 |
      | la reserva venció y cumplir la compra superaría cuatro boletas para el mismo documento en el evento | 2026-12-10 10:11 |
      | la reserva venció y cumplir la compra repetiría un descuento usado en otra compra del evento | 2026-12-10 10:11 |

  # Escenario 4
  Escenario: La pasarela rechaza el pago
    Cuando la pasarela confirma que el pago fue rechazado a las "2026-12-10 10:05"
    Entonces el pago queda rechazado
    Y la confirmación no amplía el vencimiento de la reserva

  # Escenario 5
  Escenario: La pasarela envía tres veces la misma aprobación
    Dado que la compra se puede cumplir
    Cuando la pasarela envía tres veces la misma confirmación aprobada a las "2026-12-10 10:05", "2026-12-10 10:06" y "2026-12-10 10:07"
    Entonces la confirmación se aplica una sola vez
    Y la reserva se paga una sola vez
    Y se emite un solo juego de boletas por ese pago mediante CU-07

  # Escenario 6
  Escenario: Falla el reembolso de una compra incumplible
    Dado que la pasarela aprobó a las 10:11 del 10 de diciembre un pago cuya compra ya no se puede cumplir
    Cuando falla la solicitud de reembolso
    Entonces el pago queda en estado reembolso pendiente
    Y el reembolso se reintenta según ADR-010

# [NECESITA ACLARACIÓN: ¿Qué resultado se devuelve para una referencia desconocida o cuando llegan confirmaciones contradictorias para la misma referencia?]
# [NECESITA ACLARACIÓN: ¿En qué momento se avisa al comprador si el reembolso queda pendiente, y se envía otro aviso al confirmarse?]
# [NECESITA ACLARACIÓN: ¿Qué estado conserva la reserva cuando la compra no puede cumplirse y cómo se trata una reserva anulada si llega una aprobación?]
