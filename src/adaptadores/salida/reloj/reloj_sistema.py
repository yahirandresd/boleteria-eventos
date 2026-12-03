from datetime import datetime, timedelta, timezone

from hexagono.puertos.salida.reloj import Reloj

# Hora de Colombia (S-08, America/Bogota): UTC-5 fijo, sin horario de verano.
ZONA_COLOMBIA = timezone(timedelta(hours=-5), "America/Bogota")


class RelojSistema(Reloj):
    """Reloj real: lee la hora del sistema operativo y la entrega en la hora de Colombia."""

    def ahora(self) -> datetime:
        return datetime.now(ZONA_COLOMBIA)
