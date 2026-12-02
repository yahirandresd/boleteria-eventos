from dataclasses import dataclass


@dataclass
class ResultadoReserva:
    identificador_reserva: str
    cantidad: int
    estado: str
    valor: int
    vencimiento: str
    correo: str
    celular: str
