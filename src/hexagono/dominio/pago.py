from dataclasses import dataclass
from datetime import datetime

from hexagono.dominio.estado_pago import EstadoPago


@dataclass
class Pago:
    identificador: str
    identificador_reserva: str
    referencia: str
    valor: int
    creacion: datetime
    estado: EstadoPago = EstadoPago.PENDIENTE
    respuesta_pasarela: datetime | None = None
