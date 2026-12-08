from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago
from hexagono.puertos.salida.pasarela_pago import PasarelaPago


class PasarelaDiferida(PasarelaPago):
    """Pasarela de demostración que no responde al cobrar: deja el pago pendiente y confirma después.

    Al cobrar devuelve la referencia que ya trae el pago (la genera GeneradorCodigos) y el estado
    pendiente. La confirmación posterior llega por la web de confirmaciones de CU-06 (iteración 2);
    en la iteración 1 el pago queda pendiente (DT-01).
    Los reembolsos se simulan: siempre se aceptan.
    Los mensajes se muestran en la consola.
    """

    def cobrar(self, pago: Pago) -> tuple[str, EstadoPago]:
        print(
            f"[Pasarela diferida] Cobro de {pago.valor} pesos recibido con la referencia {pago.referencia}: "
            "queda pendiente hasta la confirmación."
        )
        return pago.referencia, EstadoPago.PENDIENTE

    def reembolsar(self, referencia: str) -> None:
        print(f"[Pasarela diferida] Reembolso solicitado para la referencia {referencia}: aceptado.")
