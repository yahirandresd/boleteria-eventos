# language: es
# Traza: CU-04, EAC-03, EAC-05, OB-01, OB-05, RT-03, S-02, S-03, S-04, S-16, ADR-005, ADR-008, ADR-009, ADR-010
# Fuentes: docs/drivers.md (secciones 1 y 2), docs/vision.md (supuestos), docs/vistas/01-logica.md (Reserva y Tarifa)
Característica: Reservar boletas
  Como comprador
  quiero apartar de 1 a 4 boletas de una localidad por 10 minutos
  para tener tiempo de pagarlas con la tarifa que me corresponde

  Antecedentes:
    Dado que la fecha y hora actuales son "2026-12-10 10:00"
    Y que el evento "Concierto de fin de año" está publicado e inicia "2026-12-20 19:00"
    Y que tiene las localidades:
      | nombre       | aforo | precio |
      | General      | 100   | 40000  |
      | Preferencial | 20    | 80000  |
    Y que el comprador se identifica con documento "1053000111", correo "comprador@example.com" y celular "3000000000"

  # Escenario 1
  Escenario: Flujo básico: público general reserva cuatro boletas
    Dado que el SIA informa que "1053000111" no es estudiante ni egresado
    Cuando el comprador reserva 4 boletas de "General"
    Entonces se crea una reserva en estado "vigente" con 4 boletas y valor 160000
    Y la reserva vence a las "2026-12-10 10:10"
    Y el cupo disponible de "General" es 96

  # Escenario 2
  Esquema del escenario: Tarifa según el tipo de público, en una sola boleta
    Dado que el SIA informa que "1053000111" es "<publico>"
    Y que no ha usado su descuento en el evento
    Cuando el comprador reserva <cantidad> boletas de "<localidad>"
    Entonces se crea una reserva en estado "vigente" con valor <valor>

    Ejemplos:
      | publico               | cantidad | localidad    | valor  |
      | estudiante            | 1        | General      | 20000  |
      | estudiante            | 3        | General      | 100000 |
      | egresado              | 1        | Preferencial | 56000  |
      | egresado              | 2        | Preferencial | 136000 |
      | estudiante y egresado | 2        | General      | 60000  |
      | público general       | 1        | Preferencial | 80000  |

  # Escenario 3
  Esquema del escenario: Redondeo del descuento al peso más cercano
    Dado que la localidad "Palco" del evento tiene aforo 10 y precio 33333
    Y que el SIA informa que "1053000111" es "<publico>"
    Cuando el comprador reserva 1 boleta de "Palco"
    Entonces el valor de la reserva es <valor>

    Ejemplos:
      | publico    | valor |
      | egresado   | 23333 |
      | estudiante | 16667 |
    # Sin redondear: 23333,1 y 16666,5. Medio peso se redondea hacia arriba (S-03).

  # Escenario 4
  Escenario: Flujo alterno: el descuento ya se usó en el evento
    Dado que el SIA informa que "1053000111" es estudiante
    Y que tiene una reserva vigente de 1 boleta con descuento en el evento
    Cuando el comprador reserva 1 boleta de "General"
    Entonces se crea una reserva en estado "vigente" con valor 40000

  # Escenario 5
  Escenario: Flujo alterno: la reserva con descuento venció
    Dado que el SIA informa que "1053000111" es estudiante
    Y que su única reserva con descuento en el evento está vencida
    Cuando el comprador reserva 1 boleta de "General"
    Entonces se crea una reserva en estado "vigente" con valor 20000
    # S-04.

  # Escenario 6
  Esquema del escenario: Excepción: cantidad fuera de 1 a 4
    Cuando el comprador reserva <cantidad> boletas de "General"
    Entonces la reserva se rechaza
    Y el comprador ve que puede reservar de 1 a 4 boletas
    Y el cupo disponible de "General" sigue siendo 100

    Ejemplos:
      | cantidad |
      | 0        |
      | -1       |
      | 5        |

  # Escenario 7
  Esquema del escenario: Máximo 4 boletas por evento entre pagadas y vigentes
    Dado que el comprador tiene <pagadas> boletas pagadas y <vigentes> en reservas vigentes del evento
    Cuando el comprador reserva <cantidad> boletas de "General"
    Entonces la reserva queda "<resultado>"

    Ejemplos:
      | pagadas | vigentes | cantidad | resultado |
      | 2       | 1        | 1        | creada    |
      | 2       | 1        | 2        | rechazada |
      | 0       | 4        | 1        | rechazada |
      | 4       | 0        | 1        | rechazada |

  # Escenario 8
  Escenario: Las reservas vencidas no cuentan para el máximo
    Dado que el comprador tiene en el evento una única reserva vencida de 4 boletas
    Cuando el comprador reserva 4 boletas de "General"
    Entonces se crea una reserva en estado "vigente" con 4 boletas

  # Escenario 9
  Escenario: El máximo se respeta al reservar a la vez en dos localidades
    Dado que el comprador no tiene boletas del evento
    Cuando el mismo comprador reserva al mismo tiempo 3 boletas de "General" y 3 de "Preferencial"
    Entonces exactamente una de las dos reservas se crea
    Y la otra se rechaza por superar 4 boletas en el evento

  # Escenario 10
  Escenario: Excepción: no hay cupo suficiente
    Dado que el cupo disponible de "Preferencial" es 1
    Cuando el comprador reserva 2 boletas de "Preferencial"
    Entonces la reserva se rechaza
    Y el comprador ve que no hay cupo suficiente
    Y el cupo disponible de "Preferencial" sigue siendo 1

  # Escenario 11
  Escenario: EAC-03: veinte compradores compiten por cinco cupos
    Dado que el cupo disponible de "Preferencial" es 5
    Cuando 20 compradores distintos reservan al mismo tiempo 1 boleta de "Preferencial"
    Entonces se crean exactamente 5 reservas
    Y exactamente 15 se rechazan por falta de cupo
    Y hay 0 boletas por encima del aforo

  # Escenario 12
  Escenario: EAC-05: la reserva vence al adelantar el reloj 10 minutos
    Dado que el sistema usa el reloj controlable elegido por configuración
    Y que el comprador tiene una reserva de 2 boletas de "General" creada a las "2026-12-10 10:00"
    Cuando el reloj se adelanta hasta "2026-12-10 10:10"
    Entonces la reserva ya no está vigente
    Y sus 2 boletas vuelven al cupo disponible de "General"
    Y la demostración tomó menos de 1 minuto, con 0 archivos de código modificados

  # Escenario 13
  Esquema del escenario: EAC-05: cierre de la venta a la hora de inicio
    Dado que el sistema usa el reloj controlable elegido por configuración
    Y que la fecha y hora actuales son "<actual>"
    Cuando el comprador reserva 1 boleta de "General"
    Entonces la reserva queda "<resultado>"

    Ejemplos:
      | actual              | resultado |
      | 2026-12-20 18:59:59 | creada    |
      | 2026-12-20 19:00:00 | rechazada |

  # Escenario 14
  Esquema del escenario: Excepción: el evento no está a la venta
    Dado que el evento está en estado "<estado>"
    Cuando el comprador reserva 1 boleta de "General"
    Entonces la reserva se rechaza
    Y el comprador ve que el evento no está disponible

    Ejemplos:
      | estado    |
      | borrador  |
      | cancelado |

  # Escenario 15
  Escenario: Excepción: el SIA no responde
    Dado que el SIA no responde en 5 segundos
    Cuando el comprador reserva 1 boleta de "General"
    Entonces no se crea ninguna reserva
    Y el comprador ve que debe intentar de nuevo
    Y el cupo disponible de "General" sigue siendo 100
    # S-02.

  # Escenario 16
  Esquema del escenario: Excepción: falta un dato del comprador
    Cuando el comprador reserva 1 boleta de "General" sin indicar su "<dato>"
    Entonces la reserva se rechaza
    Y el comprador ve que falta su "<dato>"

    Ejemplos:
      | dato      |
      | documento |
      | correo    |
      | celular   |

  # Escenario 17
  Escenario: El mismo documento con otro correo o celular
    Dado que el documento "1053000111" tiene 4 boletas vigentes en el evento con el correo "comprador@example.com"
    Cuando alguien reserva 1 boleta con el documento "1053000111" y el correo "otro@example.com"
    Entonces la reserva se rechaza por superar 4 boletas en el evento
    # El máximo se cuenta por documento (S-16).

  # Escenario 18
  Escenario: Cada reserva conserva sus datos de contacto
    Dado que el documento "1053000111" tiene una reserva vigente de 1 boleta con el correo "comprador@example.com"
    Cuando alguien reserva 1 boleta con el documento "1053000111", el correo "otro@example.com" y el celular "3000000001"
    Entonces se crea una reserva en estado "vigente" con el correo "otro@example.com" y el celular "3000000001"
    Y la primera reserva conserva el correo "comprador@example.com"
    # S-16.

  # Escenario 19
  Esquema del escenario: Excepción: un dato del comprador no tiene el formato válido
    Cuando el comprador reserva 1 boleta de "General" con el <dato> "<valor>"
    Entonces la reserva se rechaza
    Y el comprador ve que su "<dato>" no tiene el formato válido
    Y el cupo disponible de "General" sigue siendo 100
    # Documento: solo números, entre 5 y 12. Correo: nombre@dominio, con un punto en el dominio y sin espacios.
    # Celular: 10 dígitos que empiezan por 3. Acordado por el equipo; el navegador lo avisa, pero el núcleo es quien rechaza.

    Ejemplos:
      | dato      | valor                 |
      | documento | 10530A0111            |
      | documento | 1234                  |
      | documento | 1234567890123         |
      | correo    | comprador@example     |
      | correo    | comprador example.com |
      | celular   | 2000000000            |
      | celular   | 300000000             |
