from hexagono.puertos.entrada.vencer_reservas import VencerReservas


class TareaVencerReservas:
    """Ejecuta una pasada de vencimiento cuando la invoca el proceso periódico."""

    def __init__(self, vencer_reservas: VencerReservas) -> None:
        self._vencer_reservas = vencer_reservas

    def ejecutar(self) -> None:
        self._vencer_reservas.ejecutar()
