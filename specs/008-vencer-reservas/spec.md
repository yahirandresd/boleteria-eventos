# language: es
# Traza: CU-08, ESC-05, EAC-05, RT-03, PA-05, S-08, ADR-008
# Fuentes: docs/drivers.md, docs/vistas/01-logica.md y specs/005-pagar-reserva/spec.md.
Característica: Vencer reservas
  Como comprador
  quiero que los cupos apartados sin pago confirmado se liberen al cumplirse el plazo
  para que vuelvan a estar disponibles para la venta

  Antecedentes:
    Dado que el evento "Concierto de fin de año" está publicado e inicia el "2026-12-20 19:00"
    Y que su localidad "General" tiene aforo 10
    Y que la única reserva de "General" apartó 2 boletas el "2026-12-10 10:00", hora de Colombia

  # Escenario 1
  Escenario: Vence una reserva sin pago al cumplirse los diez minutos
    Dado que la reserva sigue vigente y no tiene un intento de pago
    Y que a las "2026-12-10 10:09:59" el cupo disponible es 8
    Cuando la hora llega a "2026-12-10 10:10:00"
    Entonces la reserva ya no está vigente y el cupo disponible es 10
    Y al procesar los vencimientos la reserva queda en estado "vencida"

  # Escenario 2
  Escenario: Vence una reserva con pago pendiente
    Dado que la reserva está vigente y su pago está en estado "pendiente"
    Cuando la hora llega a "2026-12-10 10:10:00" sin respuesta de la pasarela
    Entonces la reserva ya no está vigente y el cupo disponible es 10
    Y al procesar los vencimientos la reserva queda en estado "vencida"
    Y el pago sigue en estado "pendiente"

  # Escenario 3
  Escenario: Una reserva pagada conserva sus boletas
    Dado que el pago de las 2 boletas se confirmó a las "2026-12-10 10:05:00"
    Y que la reserva está en estado "pagada"
    Cuando se procesan los vencimientos a las "2026-12-10 10:11:00"
    Entonces la reserva sigue en estado "pagada"
    Y el cupo disponible sigue siendo 8

  # Escenario 4
  Escenario: EAC-05: demostrar el vencimiento adelantando el reloj
    Dado que la hora actual es "2026-12-10 10:00:00"
    Y que el sistema usa el reloj controlable elegido por configuración
    Y que la reserva está vigente y el cupo disponible es 8
    Cuando un integrante del equipo adelanta el reloj 10 minutos y consulta el cupo
    Entonces la reserva ya no está vigente y el cupo disponible es 10
    Y la demostración del vencimiento tomó menos de 1 minuto con 0 archivos de código modificados
