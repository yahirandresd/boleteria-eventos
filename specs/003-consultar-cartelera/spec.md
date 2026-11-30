# language: es
# Traza: CU-03, EAC-05, OB-01, OB-02, RT-03, RT-05, S-15, ADR-003, ADR-008
# Fuentes: docs/drivers.md (secciones 1 y 2), docs/vistas/01-logica.md (cupo de la Localidad)
Característica: Consultar cartelera
  Como comprador
  quiero ver los eventos publicados y el cupo de cada localidad
  para decidir qué boletas reservar

  Antecedentes:
    Dado que la fecha y hora actuales son "2026-12-10 10:00"
    Y que el evento "Concierto de fin de año" inicia "2026-12-20 19:00" en "Teatro universitario"

  # Escenario 1
  Escenario: Flujo básico: solo aparecen los eventos publicados
    Dado que existen estos eventos con inicio posterior a la hora actual:
      | nombre                  | estado    |
      | Concierto de fin de año | publicado |
      | Obra en preparación     | borrador  |
      | Conferencia suspendida  | cancelado |
    Cuando el comprador consulta la cartelera
    Entonces ve "Concierto de fin de año" con su fecha, hora de inicio y lugar
    Y no ve "Obra en preparación" ni "Conferencia suspendida"

  # Escenario 2
  Escenario: Detalle del evento con el cupo de cada localidad
    Dado que el evento está publicado con la localidad "General", aforo 100 y precio 40000
    Y que "General" tiene 30 boletas pagadas y 5 en reservas vigentes
    Cuando el comprador consulta el detalle del evento
    Entonces ve la localidad "General" con precio 40000 y cupo disponible 65

  # Escenario 3
  Escenario: Localidad agotada
    Dado que el evento está publicado con la localidad "General" y aforo 100
    Y que "General" tiene 98 boletas pagadas y 2 en reservas vigentes
    Cuando el comprador consulta el detalle del evento
    Entonces ve la localidad "General" con cupo disponible 0

  # Escenario 4
  Escenario: EAC-05: el cupo de una reserva vencida se libera al adelantar el reloj
    Dado que el evento está publicado con la localidad "General" y aforo 100
    Y que hay una única reserva de 4 boletas en "General" creada a las "2026-12-10 10:00"
    Y que el sistema usa el reloj controlable elegido por configuración
    Cuando el reloj se adelanta hasta "2026-12-10 10:10"
    Y el comprador consulta el detalle del evento
    Entonces ve la localidad "General" con cupo disponible 100
    Y la demostración tomó menos de 1 minuto, con 0 archivos de código modificados

  # Escenario 5
  Escenario: Flujo alterno: no hay eventos publicados
    Dado que ningún evento está publicado
    Cuando el comprador consulta la cartelera
    Entonces ve un mensaje que indica que no hay eventos disponibles

  # Escenario 6
  Esquema del escenario: Excepción: detalle de un evento que no está publicado
    Dado que el evento está en estado "<estado>"
    Cuando el comprador consulta directamente el detalle del evento
    Entonces ve que el evento no está disponible
    Y no ve sus localidades

    Ejemplos:
      | estado    |
      | borrador  |
      | cancelado |

  # Escenario 7
  Escenario: El evento publicado ya inició
    Dado que el evento está publicado
    Y que la fecha y hora actuales son "2026-12-20 19:00"
    Cuando el comprador consulta la cartelera
    Entonces ve el evento con la indicación de venta cerrada
    Y no se le ofrece reservar boletas del evento
    # S-15.
