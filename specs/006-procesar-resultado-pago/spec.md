# language: es
# Traza: CU-06, ESC-03, EAC-04, S-05, S-06, S-07, ADR-006, ADR-008, ADR-010, DT-01.
# Fuentes: docs/drivers.md, docs/vision.md, docs/arquitectura.md y los ADR citados.
# Estado: propuesta para revisión del equipo.

Característica: Procesar resultado del pago
  Como comprador con un pago pendiente
  quiero que el sistema aplique el resultado que confirma la pasarela
  para conservar mis boletas si la compra se puede cumplir o recibir aviso del reembolso si no se puede cumplir

  Antecedentes:
    Dado que se registró un intento de pago pendiente asociado a una reserva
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
    Dado que la reserva pasó a vencida el "2026-12-10 10:10" y el evento publicado todavía no ha iniciado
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
    Y se avisa una sola vez al comprador y, si el reembolso sigue pendiente, se indica que está en trámite
    Y la reserva conserva su estado "<estado_reserva>" y no pasa a pagada
    Y el pago queda en reembolso pendiente o reembolsado, según la respuesta de la pasarela
    Y el comprador no recibe boletas por ese pago

    Ejemplos:
      | condición | confirmacion | estado_reserva |
      | la reserva pasó a vencida el 2026-12-10 10:10 y queda una sola boleta en General | 2026-12-10 10:11 | vencida |
      | la reserva venció el 2026-12-10 10:10 y el evento ya inició | 2026-12-20 19:00 | vencida |
      | el evento fue cancelado y la reserva quedó anulada el 2026-12-10 10:04 | 2026-12-10 10:05 | anulada |
      | la reserva venció el 2026-12-10 10:10 y el comprador ya tiene 3 boletas para el mismo documento en el evento | 2026-12-10 10:11 | vencida |
      | la reserva venció el 2026-12-10 10:10 y cumplir la compra repetiría un descuento usado en otra compra del evento | 2026-12-10 10:11 | vencida |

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
  Escenario: Reembolso pendiente y confirmación posterior sin segundo aviso
    Dado que la reserva pasó a vencida el "2026-12-10 10:10" y queda una sola boleta en "General"
    Cuando llega la aprobación a las "2026-12-10 10:11" y falla la solicitud de reembolso
    Entonces el pago queda en reembolso pendiente y la reserva sigue vencida
    Y se envía un único aviso al comprador indicando que el reembolso está en trámite
    Cuando el reembolso se confirma a las "2026-12-10 10:20" tras un reintento según ADR-010
    Entonces el pago queda reembolsado y la reserva sigue vencida
    Y no se envía un segundo aviso ni se emiten boletas

  # Escenario 7
  Escenario: Confirmación con referencia desconocida
    Cuando la pasarela envía una aprobación para la referencia desconocida "pago-no-registrado" a las "2026-12-10 10:05"
    Entonces se ignora la confirmación sin cambiar ningún pago ni reserva
    Y no se emiten boletas, no se solicita un reembolso y no se avisa al comprador

  # Escenario 8
  Escenario: Un rechazo posterior no revierte una aprobación aplicada
    Dado que la aprobación de "pago-demo-06" se aplicó a las "2026-12-10 10:05" y CU-07 emitió las 2 boletas
    Cuando la pasarela envía un rechazo para la misma referencia a las "2026-12-10 10:06"
    Entonces el pago sigue aprobado y la reserva sigue pagada
    Y no se emiten más boletas ni se solicita un reembolso

  # Escenario 9
  Escenario: Aprobación posterior para un intento rechazado
    Dado que el rechazo de "pago-demo-06" se aplicó a las "2026-12-10 10:05"
    Y que la reserva pasó a vencida el "2026-12-10 10:10"
    Cuando la pasarela confirma la aprobación para esa referencia a las "2026-12-10 10:11"
    Entonces se solicita el reembolso del cobro por el medio de pago original
    Y el pago queda en reembolso pendiente o reembolsado, según la respuesta de la pasarela
    Y la reserva sigue vencida y no se emiten boletas
    Y se avisa una sola vez al comprador

  # Escenario 10
  Escenario: Aprobación sobre una reserva anulada
    Dado que la reserva quedó anulada el "2026-12-10 10:04"
    Cuando llega la aprobación para "pago-demo-06" a las "2026-12-10 10:05"
    Entonces se solicita el reembolso por el medio de pago original
    Y el pago queda en reembolso pendiente o reembolsado, según la respuesta de la pasarela
    Y la reserva sigue anulada y no se emiten boletas
    Y se avisa una sola vez al comprador

  # Regla transversal: se conserva el primer resultado aplicado a la referencia.
  # La aprobación posterior a un rechazo solo da lugar al reembolso del cobro.
  # Los avisos de compra incumplible se envían al detectarla y no se repiten al confirmar el reembolso.
