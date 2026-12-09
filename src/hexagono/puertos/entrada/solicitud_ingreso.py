from dataclasses import dataclass


@dataclass
class SolicitudIngreso:
    """Credenciales enviadas por el organizador al ingresar."""

    usuario: str
    contrasena: str
