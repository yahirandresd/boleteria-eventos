from collections.abc import Callable

from hexagono.puertos.entrada.vencer_reservas import VencerReservas
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioVencerReservas(VencerReservas):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj

    def ejecutar(self) -> None:
        with self._crear_unidad_de_trabajo() as unidad:
            ahora = self._reloj.ahora()
            unidad.reservas.marcar_vencidas(ahora)
            unidad.confirmar()
