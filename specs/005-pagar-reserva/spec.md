# language: es
# Traza: CU-05, EAC-01, EAC-04, EAC-05, OB-01, OB-03, RT-03, RT-04, S-17, ADR-005, ADR-006, ADR-007, ADR-008, ADR-010
# Fuentes: docs/drivers.md (secciones 1 y 2), docs/vistas/01-logica.md (ciclos de vida de Reserva y Pago)
# Fuera de esta spec: confirmaciones posteriores, tardías o repetidas (CU-06) y emisión de boletas (CU-07).
Característica: Pagar reserva
  Como comprador
  quiero pagar mi reserva por un medio electrónico
  para asegurar mis boletas antes de que venza el plazo

  Antecedentes:
    Dado que el evento "Concierto de fin de año" está publicado e inicia "2026-12-20 19:00"
    Y que el comprador tiene una reserva de 2 boletas de "General" con valor 80000
    Y que la reserva se creó a las "2026-12-10 10:00" y vence a las "2026-12-10 10:10"
    Y que la fecha y hora actuales son "2026-12-10 10:03"

  # Escenario 1
  Escenario: Flujo básico: pago aprobado
    Dado que la pasarela configurada aprueba los pagos al cobrar
    Cuando el comprador paga la reserva
    Entonces la pasarela recibe un cobro por 80000
    Y el pago queda en estado "aprobado"
    Y la reserva queda en estado "pagada"
    Y el comprador ve que su pago fue aprobado

  # Escenario 2
  Escenario: Flujo alterno: pago rechazado y nuevo intento aprobado
    Dado que la pasarela rechaza el primer pago y aprueba el segundo
    Cuando el comprador paga la reserva a las "2026-12-10 10:03"
    Entonces el primer pago queda en estado "rechazado"
    Y la reserva sigue en estado "vigente" y vence a las "2026-12-10 10:10"
    Cuando el comprador paga de nuevo la reserva a las "2026-12-10 10:05"
    Entonces el segundo pago queda en estado "aprobado"
    Y la reserva queda en estado "pagada"

  # Escenario 3
  Escenario: Flujo alterno: pago pendiente
    Dado que la pasarela configurada deja los pagos pendientes
    Cuando el comprador paga la reserva
    Entonces el pago queda en estado "pendiente"
    Y la reserva sigue en estado "vigente" y vence a las "2026-12-10 10:10"
    Y el comprador ve que debe esperar la respuesta de la pasarela

  # Escenario 4
  Escenario: Excepción: ya hay un pago pendiente
    Dado que la reserva tiene un pago en estado "pendiente"
    Cuando el comprador paga de nuevo la reserva
    Entonces el intento se rechaza
    Y la pasarela no recibe otro cobro
    Y la reserva conserva un solo pago pendiente

  # Escenario 5
  Escenario: EAC-04: dos intentos simultáneos de la misma reserva
    Dado que la reserva no tiene pagos
    Cuando el comprador envía dos veces el pago al mismo tiempo
    Entonces la pasarela recibe exactamente un cobro por 80000
    Y la reserva no queda pagada dos veces

  # Escenario 6
  Escenario: Regla: el plazo sigue corriendo con el pago pendiente
    Dado que la reserva tiene un pago en estado "pendiente"
    Cuando la hora llega a "2026-12-10 10:10" sin respuesta de la pasarela
    Entonces la reserva ya no está vigente
    Y sus 2 boletas vuelven al cupo disponible de "General"
    Y el pago sigue en estado "pendiente"

  # Escenario 7
  Esquema del escenario: EAC-05: pago alrededor del vencimiento
    Dado que el sistema usa el reloj controlable elegido por configuración
    Y que la pasarela configurada aprueba los pagos al cobrar
    Y que la fecha y hora actuales son "<actual>"
    Cuando el comprador paga la reserva
    Entonces el intento de pago queda "<resultado>"
    Y la demostración tomó menos de 1 minuto, con 0 archivos de código modificados

    Ejemplos:
      | actual              | resultado |
      | 2026-12-10 10:09:59 | aceptado  |
      | 2026-12-10 10:10:00 | rechazado |

  # Escenario 8
  Escenario: EAC-05: cierre de pagos a la hora de inicio
    Dado que el sistema usa el reloj controlable elegido por configuración
    Y que la reserva se creó a las "2026-12-20 18:55" y vence a las "2026-12-20 19:05"
    Y que la fecha y hora actuales son "2026-12-20 19:00"
    Cuando el comprador paga la reserva
    Entonces el intento se rechaza porque la venta cerró
    Y la pasarela no recibe ningún cobro

  # Escenario 9
  Esquema del escenario: Excepción: la reserva no se puede pagar
    Dado que la reserva está en estado "<estado>"
    Cuando el comprador paga la reserva
    Entonces el intento se rechaza
    Y la pasarela no recibe ningún cobro

    Ejemplos:
      | estado  |
      | pagada  |
      | vencida |
      | anulada |

  # Escenario 10
  Escenario: Excepción: el documento no corresponde a la reserva
    Dado que la reserva pertenece al documento "1053000111"
    Cuando alguien intenta pagarla con el documento "1053000222"
    Entonces el intento se rechaza
    Y la pasarela no recibe ningún cobro

  # Escenario 11
  Escenario: Excepción: la pasarela no responde al cobrar
    Dado que la pasarela no responde en 10 segundos
    Cuando el comprador paga la reserva
    Entonces el pago queda en estado "pendiente"
    Y la reserva sigue en estado "vigente" y vence a las "2026-12-10 10:10"
    Y el comprador ve que debe esperar la respuesta de la pasarela
    # No se sabe si la pasarela alcanzó a cobrar (S-17).

  # Escenario 12
  Escenario: EAC-01: cambiar de pasarela por configuración
    Dado que el sistema funciona con la pasarela que responde al cobrar
    Cuando se elige en la configuración la pasarela que confirma después y se reinicia el sistema
    Y el comprador paga una reserva vigente
    Entonces el pago queda en estado "pendiente"
    Y el cambio editó 0 archivos de código

  # Escenario 13
  Escenario: EAC-01: integrar otra pasarela
    Dado que el sistema funciona con las pasarelas existentes
    Cuando un desarrollador agrega otra pasarela y la elige en la configuración
    Entonces el comprador puede pagar con ella
    Y el historial de Git muestra 0 archivos del núcleo modificados
