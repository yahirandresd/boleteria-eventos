from dataclasses import dataclass


@dataclass
class SolicitudCartelera:
    """Solicita el listado o el detalle del evento identificado."""

    identificador_evento: str | None = None
