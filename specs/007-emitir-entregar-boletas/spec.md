# language: es
# Traza: CU-07, ESC-04, EAC-02, EAC-04, EAC-06, EAC-07, OB-02, OB-03, RT-04, S-09, S-10, S-16, ADR-005, ADR-007, ADR-010, DT-05.
# Fuentes: docs/drivers.md, docs/vision.md, docs/arquitectura.md, docs/vistas/01-logica.md, docs/vistas/03-desarrollo.md, specs/006 y specs/011.
# Fuera de esta spec: aplicar el resultado del pago y avisar reembolsos (CU-06), y ver las boletas al consultar la reserva (CU-11).
# Estado: propuesta para revisión del equipo.

Característica: Emitir y entregar boletas
  Como comprador con un pago aprobado
  quiero recibir mis boletas con código único y QR
  para tener mi derecho de ingreso sin pasar por la taquilla

  Antecedentes:
    Dado que el evento "Concierto de fin de año" está publicado e inicia el "2026-12-20 19:00"
    Y que la reserva es de 2 boletas de "General" de 40000 cada una, por 80000 en total
    Y que la reserva se creó el "2026-12-10 10:00" y vence el "2026-12-10 10:10"
    Y que la reserva tiene el documento "1053000111", el correo "comprador@example.com" y el celular "3000000000"
    Y que el pago de la reserva tiene la referencia "pago-demo-06"
    Y que todas las horas corresponden a Colombia

  # Escenario 1
  Esquema del escenario: Flujo básico: emitir y entregar las boletas de una compra pagada
    Dado que <situación>
    Cuando CU-06 aplica la aprobación de "pago-demo-06" recibida a las "<aprobación>"
    Entonces se emiten exactamente 2 boletas para la reserva
    Y cada boleta tiene su propio código y un QR que representa solo ese código
    Y la reserva queda pagada con sus 2 boletas emitidas
    Y el servicio de mensajería configurado recibe 1 mensaje para el contacto de la reserva con el nombre del evento y las 2 boletas con su código y su QR
    Y la notificación queda "enviada" con 1 intento

    Ejemplos:
      | situación                                                      | aprobación       |
      | la reserva sigue vigente (escenario 1 de CU-06)                | 2026-12-10 10:05 |
      | la reserva venció y la compra es viable (escenario 2 de CU-06) | 2026-12-10 10:11 |

  # Escenario 2
  Esquema del escenario: Valor de cada boleta según la tarifa de la reserva
    Dado que la reserva de 2 boletas de "General" se creó para un comprador de tipo "<público>" con valor <valor_reserva>
    Cuando CU-06 aplica la aprobación de "pago-demo-06" a las "2026-12-10 10:05"
    Entonces se emiten 2 boletas con valores <valor_boleta_1> y <valor_boleta_2>

    Ejemplos:
      | público    | valor_reserva | valor_boleta_1 | valor_boleta_2 |
      | general    | 80000         | 40000          | 40000          |
      | estudiante | 60000         | 20000          | 40000          |

  # Escenario 3
  Escenario: No se emiten boletas en una compra que no se puede cumplir
    Dado que la reserva venció el "2026-12-10 10:10" y queda una sola boleta en "General"
    Cuando la pasarela confirma la aprobación de "pago-demo-06" a las "2026-12-10 10:11"
    Entonces CU-06 solicita el reembolso según su escenario 3
    Y no se emite ninguna boleta para la reserva
    Y no se crea ninguna notificación de entrega de boletas

  # Escenario 4
  Escenario: EAC-04: la misma aprobación llega tres veces
    Cuando la pasarela envía tres veces la misma aprobación de "pago-demo-06" a las "2026-12-10 10:05", "2026-12-10 10:06" y "2026-12-10 10:07"
    Entonces la reserva tiene exactamente 2 boletas emitidas, un solo juego por ese pago
    Y existe 1 sola notificación de entrega para la reserva
    Y el servicio de mensajería recibe 1 solo mensaje con esas boletas

  # Escenario 5
  Escenario: Flujo alterno: código repetido
    Dado que el código obtenido para la segunda boleta ya pertenece a una boleta emitida
    Cuando CU-06 aplica la aprobación de "pago-demo-06" a las "2026-12-10 10:05"
    Entonces ese código se descarta y se obtiene otro para la segunda boleta
    Y se emiten exactamente 2 boletas
    Y ninguna boleta emitida comparte su código con otra

  # Regla: ante un código repetido se obtiene otro, con un máximo de 3 intentos por boleta.
  # Si se agotan, la emisión no se guarda y queda pendiente para la tarea periódica (escenario 13).

  # Escenario 6
  Escenario: EAC-06: códigos no predecibles y sin repetir
    Dado que ya se emitieron 6 boletas en 3 compras pagadas del evento
    Cuando se revisan los códigos de esas 6 boletas y el generador de códigos
    Entonces hay 0 códigos repetidos entre las 6 boletas
    Y ningún código es consecutivo de otro
    Y la revisión del generador confirma que cada código sale de al menos 128 bits aleatorios

  # Escenario 7
  Escenario: EAC-07: falla la mensajería al entregar las boletas (S-09)
    Dado que el servicio de mensajería configurado falla al enviar
    Cuando CU-06 aplica la aprobación de "pago-demo-06" a las "2026-12-10 10:05"
    Entonces el pago sigue aprobado y la reserva sigue pagada
    Y las 2 boletas siguen emitidas con sus códigos: 0 boletas perdidas
    Y la notificación queda "pendiente" con 1 intento registrado, lista para reintento
    Y el comprador puede ver sus 2 boletas al consultar la reserva (escenario 4 de CU-11)

  # Escenario 8
  Esquema del escenario: Reintento de una notificación pendiente
    Dado que la notificación de la reserva está "pendiente" con <intentos_previos> intentos fallidos
    Cuando se reintenta el envío y el servicio de mensajería <resultado>
    Entonces la notificación queda "<estado>" con <intentos_finales> intentos registrados
    Y las boletas del mensaje son las mismas 2 boletas, con los mismos códigos
    Y no se emite ninguna boleta nueva

    Ejemplos:
      | intentos_previos | resultado          | estado    | intentos_finales |
      | 1                | entrega el mensaje | enviada   | 2                |
      | 1                | falla              | pendiente | 2                |

  # EAC-07: cada envío fallido, sea el primero (escenario 7) o un reintento (escenario 8), queda registrado para reintento.

  # Escenario 9
  Escenario: Intentos agotados: la notificación queda para atención manual (DT-05)
    Dado que la notificación de la reserva está "pendiente" con 4 intentos fallidos
    Cuando se reintenta el envío y el servicio de mensajería falla
    Entonces la notificación queda en "atención manual" con 5 intentos registrados
    Y no se vuelve a reintentar
    Y el pago sigue aprobado, la reserva sigue pagada y las 2 boletas siguen emitidas
    Y el comprador puede ver sus 2 boletas al consultar la reserva (escenario 4 de CU-11)

  # Regla: hay 5 intentos de envío en total, el primero y 4 reintentos, uno por ciclo de la tarea periódica.
  # Regla: los estados de la notificación de entrega son "pendiente", "enviada" y "atención manual".

  # Escenario 10
  Escenario: EAC-02: cambiar el servicio de mensajería por configuración
    Dado que el sistema entrega las notificaciones con el servicio de mensajería que las muestra en la consola
    Cuando se elige en la configuración el servicio que las guarda en un archivo y se reinicia el sistema
    Y CU-06 aplica la aprobación de otra compra viable
    Entonces el mensaje con las boletas queda en el archivo
    Y el cambio editó 0 archivos de código

  # Escenario 11
  Escenario: EAC-02: integrar otro servicio de mensajería
    Dado que el sistema funciona con los servicios de mensajería existentes
    Cuando un desarrollador agrega otro servicio de mensajería y lo elige en la configuración
    Entonces las boletas de una compra pagada se entregan por ese servicio
    Y el historial de Git muestra 0 archivos del núcleo modificados

  # Escenario 12
  Escenario: Reintento con la reserva anulada por la cancelación del evento
    Dado que la notificación de la reserva está "pendiente" con 1 intento fallido
    Y que CU-09 anuló la reserva al cancelar el evento
    Cuando se reintenta el envío
    Entonces el servicio de mensajería no recibe ningún mensaje con las boletas de esa reserva

  # Escenario 13
  Escenario: Se agotan los intentos por código repetido y la emisión se recupera después
    Dado que los 3 códigos obtenidos para la segunda boleta ya pertenecen a boletas emitidas
    Cuando CU-06 aplica la aprobación de "pago-demo-06" a las "2026-12-10 10:05"
    Entonces la emisión de esa reserva no se guarda: la reserva no tiene ninguna boleta emitida
    Y no se crea ninguna notificación de entrega y el servicio de mensajería no recibe ningún mensaje
    Y el pago sigue aprobado y la reserva sigue pagada
    Y la emisión de la reserva queda "pendiente"
    Cuando la tarea periódica reintenta la emisión pendiente y obtiene códigos libres
    Entonces se emiten exactamente 2 boletas para la reserva, ninguna con un código repetido
    Y la emisión deja de estar "pendiente"
    Y el servicio de mensajería recibe 1 mensaje con las 2 boletas y la notificación queda "enviada" con 1 intento
    # Así una compra pagada nunca se pierde (EAC-07) y nunca queda un juego parcial de boletas.
    # Una reserva «pagada» con la emisión pendiente sigue descontando su cupo (docs/vistas/01-logica.md).
    # Al consultarla (CU-11), el comprador la ve pagada y todavía sin boletas.

  # Escenario 14
  Escenario: Se cancela el evento mientras la emisión está pendiente
    Dado que la emisión de la reserva quedó "pendiente" como en el escenario 13
    Y que todavía no existe ninguna boleta ni notificación de entrega para la reserva
    Y que CU-09 anuló la reserva al cancelar el evento
    Cuando la tarea periódica reintenta la emisión pendiente
    Entonces no se emite ninguna boleta para la reserva
    Y no se crea ninguna notificación de entrega y el servicio de mensajería no recibe ningún mensaje
    Y la emisión deja de estar "pendiente"
    # El reembolso y el aviso de la cancelación los define CU-09.

  # Regla transversal: la emisión la inicia CU-06 al aplicar una aprobación viable; hay una boleta por cupo pagado (docs/vistas/01-logica.md).
  # Regla transversal: CU-07 solo entrega boletas de reservas pagadas. El estado final de la notificación de una reserva anulada y el aviso de cancelación los define CU-09.
  # Costo aceptado (ADR-010): si el proceso cae después de un envío y antes de registrarlo, el comprador puede recibir el mismo mensaje dos veces.
