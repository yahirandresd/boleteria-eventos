from dataclasses import dataclass


@dataclass
class SolicitudConsultaReserva:
    identificador_reserva: str
    documento: str
