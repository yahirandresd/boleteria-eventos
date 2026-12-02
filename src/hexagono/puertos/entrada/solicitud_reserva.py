from dataclasses import dataclass


@dataclass
class SolicitudReserva:
    identificador_evento: str
    nombre_localidad: str
    cantidad: int
    documento: str | None = None
    correo: str | None = None
    celular: str | None = None
