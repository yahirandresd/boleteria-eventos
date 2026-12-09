from collections.abc import Callable, Iterable
from contextlib import AbstractContextManager

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.salida.pasarela_pago import PasarelaPago
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioReembolsarPago:
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        pasarela: PasarelaPago,
        bloquear_referencia: Callable[[str], AbstractContextManager[bool]],
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._pasarela = pasarela
        self._bloquear_referencia = bloquear_referencia

    def ejecutar_pendientes(self, referencias: Iterable[str]) -> int:
        """Intenta las devoluciones de una cancelación ya confirmada.

        Devuelve cuántas referencias quedan pendientes para el reintento.
        """
        return sum(not self.ejecutar(referencia) for referencia in dict.fromkeys(referencias))

    def ejecutar(self, referencia: str) -> bool:
        """Intenta una devolución pendiente y devuelve si quedó confirmada."""
        with self._bloquear_referencia(referencia) as adquirido:
            if not adquirido:
                return False
            with self._crear_unidad_de_trabajo() as unidad:
                pago = unidad.pagos.obtener_por_referencia(referencia)
                if pago is None:
                    raise ErrorPago("No existe un pago con esa referencia.")
                if pago.estado != EstadoPago.REEMBOLSO_PENDIENTE:
                    return pago.estado == EstadoPago.REEMBOLSADO

                pago.registrar_intento_reembolso()
                unidad.pagos.actualizar(pago)
                unidad.confirmar()

            try:
                self._pasarela.reembolsar(referencia)
            except ErrorPago:
                return False

            with self._crear_unidad_de_trabajo() as unidad:
                pago = unidad.pagos.obtener_por_referencia(referencia)
                if pago is None:
                    raise ErrorPago("No existe un pago con esa referencia.")
                pago.marcar_reembolsado()
                unidad.pagos.actualizar(pago)
                unidad.notificaciones.confirmar_reembolso_en_aviso_pendiente(referencia)
                unidad.confirmar()

            return True
