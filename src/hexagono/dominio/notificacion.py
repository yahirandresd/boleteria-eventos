from dataclasses import dataclass


@dataclass
class Notificacion:
    tipo: str
    identificador_reserva: str
    destinatario: str
    contenido: str
    referencia_pago: str | None = None
    estado: str = "pendiente"
    intentos: int = 0
