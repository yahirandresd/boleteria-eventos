from dataclasses import dataclass


@dataclass
class DatosLocalidad:
    """Nombre, aforo y precio en pesos de una localidad del evento que se registra."""

    nombre: str
    aforo: int
    precio: int
