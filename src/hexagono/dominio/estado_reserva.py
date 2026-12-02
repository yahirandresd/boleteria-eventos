from enum import Enum


class EstadoReserva(str, Enum):
    VIGENTE = "vigente"
    PAGADA = "pagada"
    VENCIDA = "vencida"
    ANULADA = "anulada"
