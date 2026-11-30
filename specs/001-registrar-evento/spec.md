# language: es
# Traza: CU-01, OB-02, RT-05, S-12, S-13, S-14, ADR-009
# Fuentes: docs/drivers.md (sección 1), docs/vistas/01-logica.md (ciclo de vida del Evento)
# El acceso con sesión a toda la administración (EAC-06) se especifica en CU-12.
Característica: Registrar evento
  Como organizador
  quiero registrar un evento con sus localidades en borrador
  para prepararlo antes de ponerlo a la venta

  Antecedentes:
    Dado que la fecha y hora actuales son "2026-12-10 10:00"

  # Escenario 1
  Escenario: Flujo básico: registro con dos localidades
    Cuando el organizador registra el evento "Concierto de fin de año" con fecha "2026-12-20", hora de inicio "19:00" y lugar "Teatro universitario"
    Y con las localidades:
      | nombre       | aforo | precio |
      | General      | 100   | 40000  |
      | Preferencial | 20    | 80000  |
    Entonces el evento queda registrado en estado "borrador"
    Y conserva las dos localidades con su aforo y su precio
    Y el evento no aparece en la cartelera
    Y no se pueden reservar boletas del evento

  # Escenario 2
  Escenario: Flujo alterno: registro con una sola localidad
    Cuando el organizador registra un evento completo con la única localidad "General", aforo 50 y precio 15000
    Entonces el evento queda registrado en estado "borrador" con una localidad

  # Escenario 3
  Esquema del escenario: Excepción: falta un dato obligatorio
    Cuando el organizador registra un evento sin "<dato>"
    Entonces el registro se rechaza
    Y el organizador ve que falta "<dato>"
    Y no se guarda ningún evento

    Ejemplos:
      | dato           |
      | nombre         |
      | fecha          |
      | hora de inicio |
      | lugar          |

  # Escenario 4
  Escenario: Excepción: evento sin localidades
    Cuando el organizador registra un evento sin ninguna localidad
    Entonces el registro se rechaza
    Y el organizador ve que se requiere al menos una localidad
    Y no se guarda ningún evento

  # Escenario 5
  Esquema del escenario: Excepción: aforo o precio no válidos
    Cuando el organizador registra un evento con la localidad "General", aforo <aforo> y precio <precio>
    Entonces el registro se rechaza
    Y el organizador ve que el "<campo>" no es válido
    Y no se guarda ningún evento

    Ejemplos:
      | aforo | precio | campo  |
      | 0     | 40000  | aforo  |
      | -5    | 40000  | aforo  |
      | 100   | -1     | precio |
      | 100   | 0      | precio |
    # El precio mínimo es 1 peso (S-12).

  # Escenario 6
  Escenario: Excepción: dos localidades con el mismo nombre
    Cuando el organizador registra un evento con dos localidades llamadas "General"
    Entonces el registro se rechaza
    Y el organizador ve que el nombre "General" está repetido
    Y no se guarda ningún evento
    # S-13.

  # Escenario 7
  Escenario: Excepción: fecha y hora de inicio en el pasado
    Cuando el organizador registra un evento con fecha "2026-12-09" y hora de inicio "19:00"
    Entonces el registro se rechaza
    Y el organizador ve que la fecha y hora de inicio deben ser posteriores a las actuales
    Y no se guarda ningún evento
    # S-14.
