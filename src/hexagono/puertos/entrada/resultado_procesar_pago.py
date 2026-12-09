from dataclasses import dataclass


@dataclass
class ResultadoProcesarPago:
    estado: str | None
    reembolso_registrado: bool = False
