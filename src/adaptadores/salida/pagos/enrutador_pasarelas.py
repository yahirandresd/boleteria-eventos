from collections.abc import Mapping

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.salida.pasarela_pago import PasarelaPago


class EnrutadorPasarelas(PasarelaPago):
    """Cobra con la pasarela activa y reembolsa con la que recibió el cobro (ADR-006).

    Recibe las pasarelas ya creadas, cada una con su nombre, y el nombre de la activa. La
    configuración las elige con PASARELAS y PASARELA_ACTIVA (ADR-007), así que cambiar de
    pasarela o agregar otra no modifica este archivo ni el núcleo (escenarios 12 y 13).

    Antes de cobrar anota qué pasarela recibe cada referencia, para reembolsar con ella aunque
    la activa sea otra. Esa relación se guarda en memoria: se pierde al reiniciar el sistema.
    """

    def __init__(self, pasarelas: Mapping[str, PasarelaPago], activa: str) -> None:
        if activa not in pasarelas:
            raise ValueError(f"La pasarela activa {activa!r} no está entre las pasarelas configuradas.")
        self._pasarelas = dict(pasarelas)
        self._activa = activa
        self._pasarela_por_referencia: dict[str, str] = {}

    def cobrar(self, pago: Pago) -> tuple[str, EstadoPago]:
        # Se anota antes de cobrar: si la pasarela no responde, pudo haber cobrado igual (S-17).
        self._pasarela_por_referencia[pago.referencia] = self._activa
        return self._pasarelas[self._activa].cobrar(pago)

    def reembolsar(self, referencia: str) -> None:
        nombre = self._pasarela_por_referencia.get(referencia)
        if nombre is None:
            raise ErrorPago(f"No se sabe qué pasarela cobró la referencia {referencia}.")
        self._pasarelas[nombre].reembolsar(referencia)
