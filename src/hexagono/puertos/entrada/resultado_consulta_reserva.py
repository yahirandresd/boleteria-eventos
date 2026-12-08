from dataclasses import dataclass


# Código y representación del QR de una boleta emitida.
DatosBoleta = tuple[str, str]


@dataclass
class ResultadoConsultaReserva:
    """Un resultado vacío indica que no se identificó la reserva."""

    estado_reserva: str | None = None
    estado_pago: str | None = None
    vencimiento: str | None = None
    boletas: tuple[DatosBoleta, ...] = ()
