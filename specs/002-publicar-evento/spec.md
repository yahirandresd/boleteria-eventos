# language: es
# Traza: CU-02, OB-02, RT-03, S-14, ADR-005, ADR-008, ADR-009
# Fuentes: docs/drivers.md (sección 1), docs/vistas/01-logica.md (ciclo de vida del Evento)
# El acceso con sesión a toda la administración (EAC-06) se especifica en CU-12.
Característica: Publicar evento
  Como organizador
  quiero publicar un evento que está en borrador
  para que aparezca en la cartelera y se puedan reservar sus boletas

  Antecedentes:
    Dado que la fecha y hora actuales son "2026-12-10 10:00"
    Y que existe el evento "Concierto de fin de año" con inicio "2026-12-20 19:00" y la localidad "General", aforo 100 y precio 40000

  # Escenario 1
  Escenario: Flujo básico: publicar un evento en borrador
    Dado que el evento está en estado "borrador"
    Cuando el organizador publica el evento
    Entonces el evento queda en estado "publicado"
    Y aparece en la cartelera
    Y se pueden reservar sus boletas

  # Escenario 2
  Escenario: Regla: las localidades no se modifican después de publicar
    Dado que el evento está en estado "publicado"
    Cuando el organizador intenta cambiar el aforo de "General" a 150
    Entonces el cambio se rechaza
    Y el organizador ve que las localidades de un evento publicado no se modifican
    Y el aforo de "General" sigue siendo 100

  # Escenario 3
  Escenario: Excepción: el evento ya está publicado
    Dado que el evento está en estado "publicado"
    Cuando el organizador publica el evento
    Entonces la publicación se rechaza
    Y el evento sigue en estado "publicado"

  # Escenario 4
  Escenario: Excepción: el evento está cancelado
    Dado que el evento está en estado "cancelado"
    Cuando el organizador publica el evento
    Entonces la publicación se rechaza
    Y el evento sigue en estado "cancelado"
    Y no aparece en la cartelera

  # Escenario 5
  Escenario: Excepción: ya llegó la hora de inicio
    Dado que el evento está en estado "borrador"
    Y que la fecha y hora actuales son "2026-12-20 19:00"
    Cuando el organizador publica el evento
    Entonces la publicación se rechaza
    Y el evento sigue en estado "borrador"
    # S-14.

  # Escenario 6
  Escenario: Excepción: el evento no existe
    Cuando el organizador publica un evento que no existe
    Entonces la publicación se rechaza
    Y el organizador ve que el evento no existe
