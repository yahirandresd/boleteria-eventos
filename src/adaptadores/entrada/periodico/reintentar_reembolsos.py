import logging
from collections.abc import Callable

from hexagono.aplicacion.servicio_reembolsar_pago import ServicioReembolsarPago
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo

logger = logging.getLogger(__name__)


class TareaReintentarReembolsos:
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reembolsar_pago: ServicioReembolsarPago,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reembolsar_pago = reembolsar_pago

    def ejecutar(self) -> None:
        with self._crear_unidad_de_trabajo() as unidad:
            referencias = unidad.pagos.listar_referencias_reembolso_pendiente()

        for referencia in referencias:
            try:
                self._reembolsar_pago.ejecutar(referencia)
            except Exception:
                logger.exception("Falló el reintento de reembolso de %s.", referencia)
