import json
from pathlib import Path
from typing import NoReturn

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.salida.pasarela_pago import PasarelaPago

# Respuestas de la pasarela simulada, en la misma carpeta del adaptador.
RESPUESTAS = Path(__file__).with_name("respuestas_pasarela_inmediata.json")


class PasarelaInmediata(PasarelaPago):
    """Pasarela de demostración que responde al cobrar, sin conectarse a una pasarela real (ADR-006).

    Formato del archivo de respuestas:
        {"rechazar_primer_intento": ["<identificador de reserva>"]}

    El primer cobro de cada reserva de "rechazar_primer_intento" se rechaza y los siguientes se
    aprueban (escenario 2). Los cobros de las demás reservas se aprueban. Si el archivo no existe,
    se aprueban todos. El archivo se lee en cada cobro, así que cambiarlo no exige reiniciar; los
    rechazos ya hechos se recuerdan en memoria hasta reiniciar el sistema.

    La referencia es la que ya trae el pago: la genera el núcleo con GeneradorCodigos (ADR-007).
    Cada cobro y cada reembolso se muestran en la consola.
    """

    def __init__(self, ruta_respuestas: str | Path = RESPUESTAS) -> None:
        self._ruta_respuestas = Path(ruta_respuestas)
        self._reservas_rechazadas: set[str] = set()

    def cobrar(self, pago: Pago) -> tuple[str, EstadoPago]:
        reserva = pago.identificador_reserva
        if reserva in self._reservas_a_rechazar() and reserva not in self._reservas_rechazadas:
            self._reservas_rechazadas.add(reserva)
            estado = EstadoPago.RECHAZADO
        else:
            estado = EstadoPago.APROBADO
        print(
            f"[Pasarela inmediata] Cobro de {pago.valor} pesos de la reserva {reserva} "
            f"con referencia {pago.referencia}: {estado.value}."
        )
        return pago.referencia, estado

    def reembolsar(self, referencia: str) -> None:
        # Los reembolsos reales llegan con CU-06 y CU-09: aquí solo se registra la solicitud.
        print(f"[Pasarela inmediata] Reembolso solicitado del cobro con referencia {referencia}.")

    def _reservas_a_rechazar(self) -> set[str]:
        if not self._ruta_respuestas.exists():
            return set()
        try:
            datos = json.loads(self._ruta_respuestas.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self._fallar(f"No se pudo leer {self._ruta_respuestas}: {error}")
        reservas = datos.get("rechazar_primer_intento") if isinstance(datos, dict) else None
        if not isinstance(reservas, list) or not all(isinstance(reserva, str) for reserva in reservas):
            self._fallar(f"El archivo {self._ruta_respuestas} no tiene el formato esperado.")
        return set(reservas)

    @staticmethod
    def _fallar(detalle: str) -> NoReturn:
        print(f"[Pasarela inmediata] Falla: {detalle}")
        raise ErrorPago(detalle)
