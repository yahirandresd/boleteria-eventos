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

    def aprobar(self, ahora: datetime) -> None:
        self._registrar_respuesta(EstadoPago.APROBADO, ahora)

    def rechazar(self, ahora: datetime) -> None:
        self._registrar_respuesta(EstadoPago.RECHAZADO, ahora)

    def _registrar_respuesta(self, estado: EstadoPago, ahora: datetime) -> None:
        if self.estado == EstadoPago.PENDIENTE:
            self.estado = estado
            self.respuesta_pasarela = ahora
