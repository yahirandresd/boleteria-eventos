class ErrorEdicionEvento(Exception):
    """Indica que el caso de uso rechazó la edición de un evento: no existe, no está en borrador o es un evento publicado al que se le cambian las localidades."""
