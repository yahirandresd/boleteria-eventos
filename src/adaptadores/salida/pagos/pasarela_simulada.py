from collections.abc import Callable

from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.salida.pasarela_pago import PasarelaPago


class PasarelaSimulada(PasarelaPago):
    _registrar_reembolso: Callable[[str], bool] | None = None

    def configurar_registro_reembolsos(self, registrar: Callable[[str], bool]) -> None:
        self._registrar_reembolso = registrar

    def reembolsar(self, referencia: str) -> None:
        if self._registrar_reembolso is None:
            raise ErrorPago("Falta configurar el registro de reembolsos simulados.")
        if self._registrar_reembolso(referencia):
            print(f"[Pasarela simulada] Reembolso aplicado a la referencia {referencia}.")
