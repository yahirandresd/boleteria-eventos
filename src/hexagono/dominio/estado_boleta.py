from enum import Enum


class EstadoBoleta(str, Enum):
    EMITIDA = "emitida"
    ANULADA = "anulada"
