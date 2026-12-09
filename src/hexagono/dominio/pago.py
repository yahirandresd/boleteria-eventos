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
    intentos_reembolso: int = 0
    numero_intento: int | None = None

    def aprobar(self, ahora: datetime) -> None:
        self._registrar_respuesta(EstadoPago.APROBADO, ahora)

    def rechazar(self, ahora: datetime) -> None:
        self._registrar_respuesta(EstadoPago.RECHAZADO, ahora)

    def marcar_reembolso_pendiente(self) -> None:
        """Registra una devolución de un cobro confirmado."""
        if self.estado in (EstadoPago.REEMBOLSO_PENDIENTE, EstadoPago.REEMBOLSADO):
            return
        if self.estado not in (EstadoPago.PENDIENTE, EstadoPago.APROBADO, EstadoPago.RECHAZADO):
            raise ValueError("El pago no admite un reembolso.")
        self.estado = EstadoPago.REEMBOLSO_PENDIENTE

    def marcar_reembolsado(self) -> None:
        if self.estado == EstadoPago.REEMBOLSADO:
            return
        if self.estado != EstadoPago.REEMBOLSO_PENDIENTE:
            raise ValueError("El pago no tiene un reembolso pendiente.")
        self.estado = EstadoPago.REEMBOLSADO

    def registrar_intento_reembolso(self) -> None:
        """Cuenta un intento de devolución mientras el reembolso está pendiente."""
        if self.estado != EstadoPago.REEMBOLSO_PENDIENTE:
            raise ValueError("El pago no tiene un reembolso pendiente.")
        self.intentos_reembolso += 1


    def _registrar_respuesta(self, estado: EstadoPago, ahora: datetime) -> None:
        if self.estado == EstadoPago.PENDIENTE:
            self.estado = estado
            self.respuesta_pasarela = ahora
