from enum import Enum


class EstadoPago(str, Enum):
    PENDIENTE = "pendiente"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"
    REEMBOLSO_PENDIENTE = "reembolso_pendiente"
    REEMBOLSADO = "reembolsado"
