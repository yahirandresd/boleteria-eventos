class ErrorPublicacionEvento(Exception):
    """Indica que el caso de uso rechazó la publicación de un evento: ya está publicado, está cancelado, ya llegó su hora de inicio o no existe."""
