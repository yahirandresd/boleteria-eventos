from dataclasses import dataclass


@dataclass
class Organizador:
    """Cuenta del organizador, con el resumen y la sal de su clave."""

    usuario: str
    resumen_clave: str
    sal: str
