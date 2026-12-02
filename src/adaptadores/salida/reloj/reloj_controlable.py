from datetime import datetime, timedelta, timezone

from hexagono.puertos.salida.reloj import Reloj

# Hora de Colombia (S-08, America/Bogota): UTC-5 fijo, sin horario de verano.
ZONA_COLOMBIA = timezone(timedelta(hours=-5), "America/Bogota")


class RelojControlable(Reloj):
    """Reloj de demostración en memoria: no avanza solo, únicamente cuando se adelanta."""

    def __init__(self, inicio: datetime | None = None) -> None:
        if inicio is None:
            inicio = datetime.now(ZONA_COLOMBIA)
        self._actual = self._en_colombia(inicio)

    def ahora(self) -> datetime:
        return self._actual

    def adelantar(self, tiempo: timedelta) -> None:
        if tiempo < timedelta(0):
            raise ValueError("El reloj controlable solo se puede adelantar.")
        self._actual += tiempo

    def adelantar_hasta(self, momento: datetime) -> None:
        self.adelantar(self._en_colombia(momento) - self._actual)

    @staticmethod
    def _en_colombia(momento: datetime) -> datetime:
        if momento.tzinfo is None:
            return momento.replace(tzinfo=ZONA_COLOMBIA)
        return momento.astimezone(ZONA_COLOMBIA)
