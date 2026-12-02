from enum import Enum


class EstadoEvento(str, Enum):
    BORRADOR = "borrador"
    PUBLICADO = "publicado"
    CANCELADO = "cancelado"
