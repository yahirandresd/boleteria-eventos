from adaptadores.salida.pagos.pasarela_inmediata import PasarelaInmediata
from hexagono.errores.error_pago import ErrorPago


class PasarelaFalloPrimerReembolso(PasarelaInmediata):
    """Pasarela de demostración que falla una vez por referencia antes de devolver."""

    def __init__(self) -> None:
        super().__init__()
        self._reembolsos_fallidos: set[str] = set()

    def reembolsar(self, referencia: str) -> None:
        if referencia not in self._reembolsos_fallidos:
            self._reembolsos_fallidos.add(referencia)
            raise ErrorPago("La pasarela simulada rechazó el primer reembolso.")
        super().reembolsar(referencia)
