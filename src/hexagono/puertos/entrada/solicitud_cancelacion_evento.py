from dataclasses import dataclass


@dataclass
class SolicitudCancelacionEvento:
    """Identificador del evento que el organizador quiere cancelar."""

    identificador_evento: str
