from dataclasses import dataclass

from hexagono.dominio.estado_boleta import EstadoBoleta
from hexagono.dominio.reserva import Reserva


@dataclass
class Boleta:
    identificador: int | None
    identificador_reserva: str
    codigo: str
    qr: str
    valor: int
    estado: EstadoBoleta

    @classmethod
    def crear_juego(
        cls,
        reserva: Reserva,
        codigos: list[str],
        qrs: list[str],
    ) -> tuple["Boleta", ...]:
        """Arma una boleta por cupo pagado, aplicando el descuento solo a la primera."""
        if len(codigos) != reserva.cantidad or len(qrs) != reserva.cantidad:
            raise ValueError("Se requiere un código y un QR por cada boleta de la reserva.")

        precio = reserva.localidad.precio
        valor_primera = (
            reserva.valor - precio * (reserva.cantidad - 1)
            if reserva.descuento_aplicado
            else precio
        )
        return tuple(
            cls(
                identificador=None,
                identificador_reserva=reserva.identificador,
                codigo=codigo,
                qr=qr,
                valor=valor_primera if indice == 0 else precio,
                estado=EstadoBoleta.EMITIDA,
            )
            for indice, (codigo, qr) in enumerate(zip(codigos, qrs, strict=True))
        )

    def anular(self) -> None:
        """Deja la boleta anulada; el código se conserva."""
        self.estado = EstadoBoleta.ANULADA
