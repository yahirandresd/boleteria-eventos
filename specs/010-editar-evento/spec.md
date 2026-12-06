# language: es
# Traza: CU-10, CU-01, CU-02, OB-02, RT-03, S-11, S-12, S-13, S-14, ADR-005, ADR-008, ADR-009
# Fuentes: docs/drivers.md (sección 1), docs/vision.md (S-11), docs/vistas/01-logica.md (ciclo de vida del Evento)
# y specs/002-publicar-evento/spec.md (escenario 2, que quedó pendiente hasta este caso de uso).
# Las reglas de los datos y de las localidades son las mismas del registro (CU-01).
# El acceso con sesión a toda la administración (EAC-06) se especifica en CU-12.
# [NECESITA ACLARACIÓN: Mientras CU-12 no esté en main, ¿la pantalla de editar funciona sin sesión, como registrar y publicar (DT-08), o se espera a CU-12 para habilitarla?]
Característica: Editar evento en borrador
  Como organizador
  quiero cambiar los datos y las localidades de un evento mientras está en borrador
  para corregirlo o completarlo antes de ponerlo a la venta

  Antecedentes:
    Dado que la fecha y hora actuales son "2026-12-10 10:00"
    Y que existe el evento "Concierto de fin de año" con inicio "2026-12-20 19:00" y lugar "Teatro universitario"
    Y que el evento tiene las localidades:
      | nombre       | aforo | precio |
      | General      | 100   | 40000  |
      | Preferencial | 20    | 80000  |

  # Escenario 1
  Escenario: Flujo básico: cambiar los datos del evento y una localidad
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento con nombre "Gala de fin de año", fecha "2026-12-21", hora de inicio "18:30" y lugar "Auditorio central"
    Y deja las localidades:
      | nombre       | aforo | precio |
      | General      | 150   | 35000  |
      | Preferencial | 20    | 80000  |
    Entonces el evento conserva su identificador
    Y queda con nombre "Gala de fin de año", inicio "2026-12-21 18:30" y lugar "Auditorio central"
    Y "General" queda con aforo 150 y precio 35000
    Y el evento sigue en estado "borrador"
    Y el evento no aparece en la cartelera

  # Escenario 2
  Escenario: Flujo alterno: agregar una localidad
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento sin cambiar sus datos y deja las localidades:
      | nombre       | aforo | precio |
      | General      | 100   | 40000  |
      | Preferencial | 20    | 80000  |
      | Palco        | 8     | 120000 |
    Entonces el evento queda con tres localidades
    Y "Palco" queda con aforo 8 y precio 120000
    Y el evento sigue en estado "borrador"

  # Escenario 3
  Escenario: Flujo alterno: quitar una localidad
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento sin cambiar sus datos y deja solo la localidad "General", aforo 100 y precio 40000
    Entonces el evento queda con la única localidad "General"
    Y ya no tiene la localidad "Preferencial"
    Y el evento sigue en estado "borrador"
    # Un evento en borrador no tiene reservas (CU-04 solo reserva eventos publicados),
    # así que cambiar o quitar una localidad no afecta ninguna reserva.

  # Escenario 4
  Escenario: Flujo alterno: cambiar el nombre de una localidad
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento y cambia el nombre de la localidad "Preferencial" por "VIP", sin cambiar su aforo ni su precio
    Entonces el evento queda con las localidades "General" y "VIP"
    Y "VIP" queda con aforo 20 y precio 80000
    # [NECESITA ACLARACIÓN: S-11 permite editar las localidades. ¿Eso incluye cambiarles el nombre, o solo su aforo y su precio?]

  # Escenario 5
  Escenario: Flujo alterno: reprogramar un borrador cuya hora de inicio ya pasó
    Dado que el evento está en estado "borrador"
    Y que la fecha y hora actuales son "2026-12-21 09:00"
    Cuando el organizador edita el evento con fecha "2026-12-27" y hora de inicio "19:00", sin cambiar sus otros datos
    Entonces el evento queda con inicio "2026-12-27 19:00"
    Y el evento sigue en estado "borrador"
    # S-11 permite editar el borrador hasta publicarlo, y S-14 pide un inicio posterior al actual.

  # Escenario 6
  Esquema del escenario: Excepción: falta un dato obligatorio
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento y deja vacío "<dato>"
    Entonces la edición se rechaza
    Y el organizador ve que falta "<dato>"
    Y el evento conserva todos sus datos y sus localidades anteriores

    Ejemplos:
      | dato           |
      | nombre         |
      | fecha          |
      | hora de inicio |
      | lugar          |

  # Escenario 7
  Escenario: Excepción: quitar todas las localidades
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento y quita las localidades "General" y "Preferencial"
    Entonces la edición se rechaza
    Y el organizador ve que se requiere al menos una localidad
    Y el evento conserva sus dos localidades

  # Escenario 8
  Esquema del escenario: Excepción: aforo o precio no válidos
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita la localidad "General" con aforo <aforo> y precio <precio>
    Entonces la edición se rechaza
    Y el organizador ve que el "<campo>" no es válido
    Y "General" sigue con aforo 100 y precio 40000

    Ejemplos:
      | aforo | precio | campo  |
      | 0     | 40000  | aforo  |
      | -5    | 40000  | aforo  |
      | 100   | -1     | precio |
      | 100   | 0      | precio |
    # El precio mínimo es 1 peso (S-12).

  # Escenario 9
  Escenario: Excepción: dos localidades con el mismo nombre
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento y agrega otra localidad llamada "General", aforo 30 y precio 20000
    Entonces la edición se rechaza
    Y el organizador ve que el nombre "General" está repetido
    Y el evento conserva sus dos localidades
    # S-13.

  # Escenario 10
  Escenario: Excepción: fecha y hora de inicio en el pasado
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento con fecha "2026-12-09" y hora de inicio "19:00"
    Entonces la edición se rechaza
    Y el organizador ve que la fecha y hora de inicio deben ser posteriores a las actuales
    Y el evento conserva el inicio "2026-12-20 19:00"
    # S-14.
    # [NECESITA ACLARACIÓN: Si la hora de inicio de un borrador ya pasó y el organizador solo cambia otro dato (por ejemplo, el precio) sin reprogramarlo, ¿la edición se rechaza por el inicio en el pasado, como en el registro?]

  # Escenario 11
  Escenario: Regla: la edición se aplica completa o no se aplica
    Dado que el evento está en estado "borrador"
    Cuando el organizador edita el evento con nombre "Gala de fin de año"
    Y en la misma edición agrega la localidad "Palco" con aforo 0 y precio 120000
    Entonces la edición se rechaza
    Y el organizador ve que el "aforo" no es válido
    Y el nombre del evento sigue siendo "Concierto de fin de año"
    Y el evento conserva sus dos localidades sin "Palco"
    # [NECESITA ACLARACIÓN: Se propone que, si un dato de la edición no es válido, no se guarde ningún cambio, igual que en el registro (CU-01), donde un rechazo no guarda nada. ¿Se confirma?]

  # Escenario 12
  Escenario: Regla: las localidades no se modifican después de publicar
    Dado que el evento está en estado "publicado"
    Cuando el organizador intenta cambiar el aforo de "General" a 150
    Entonces el cambio se rechaza
    Y el organizador ve que las localidades de un evento publicado no se modifican
    Y el aforo de "General" sigue siendo 100
    # Cubre el escenario 2 de specs/002-publicar-evento/spec.md, que quedó pendiente hasta CU-10.

  # Escenario 13
  Esquema del escenario: Excepción: el evento no está en borrador
    Dado que el evento está en estado "<estado>"
    Cuando el organizador edita el evento con lugar "Auditorio central"
    Entonces la edición se rechaza
    Y el organizador ve que solo se puede editar un evento en borrador
    Y el evento sigue en estado "<estado>" con lugar "Teatro universitario"

    Ejemplos:
      | estado    |
      | publicado |
      | cancelado |
    # S-11: el borrador se edita hasta publicarlo. Un evento cancelado no vuelve a borrador (ciclo de vida del Evento).

  # Escenario 14
  Escenario: Excepción: el evento no existe
    Cuando el organizador edita un evento que no existe
    Entonces la edición se rechaza
    Y el organizador ve que el evento no existe

  # [NECESITA ACLARACIÓN: El plan de CU-01 deja para CU-10 «editar o eliminar un evento en borrador», y drivers.md lo describe como «CRUD». ¿CU-10 incluye eliminar un evento en borrador, o solo editarlo? Esta especificación cubre solo la edición.]
