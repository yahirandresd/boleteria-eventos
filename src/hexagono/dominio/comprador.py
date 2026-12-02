from dataclasses import dataclass


@dataclass
class Comprador:
    documento: str
    correo: str
    celular: str
