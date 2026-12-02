from dataclasses import dataclass


@dataclass
class Localidad:
    nombre: str
    aforo: int
    precio: int
