from dataclasses import dataclass


@dataclass
class SolicitudPago:
    identificador_reserva: str
    documento: str
