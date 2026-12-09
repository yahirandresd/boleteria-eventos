from dataclasses import dataclass


@dataclass
class ResultadoProcesarPago:
    estado: str | None
    reembolso_registrado: bool = False
    reserva_con_aviso: str | None = None
    reserva_con_emision: str | None = None
