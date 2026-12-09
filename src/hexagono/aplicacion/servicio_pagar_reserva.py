from collections.abc import Callable

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago
from hexagono.puertos.entrada.pagar_reserva import PagarReserva
from hexagono.puertos.entrada.procesar_resultado_pago import ProcesarResultadoPago
from hexagono.puertos.entrada.resultado_pago import ResultadoPago
from hexagono.puertos.entrada.solicitud_procesar_resultado_pago import SolicitudProcesarResultadoPago
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.pasarela_pago import PasarelaPago
from hexagono.dominio.reserva import Reserva
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.entrada.solicitud_pago import SolicitudPago
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


def validar_reserva_para_pago(
    solicitud: SolicitudPago,
    unidad: UnidadDeTrabajo,
    reloj: Reloj,
) -> Reserva:
    """Verifica si se puede iniciar el pago dentro de una unidad de trabajo abierta."""
    reserva = unidad.reservas.obtener_por_identificador(solicitud.identificador_reserva)
    if reserva is None or reserva.comprador.documento != solicitud.documento:
        raise ErrorPago("La reserva no existe o el documento no corresponde.")

    ahora = reloj.ahora()
    if not reserva.evento.esta_a_la_venta(ahora):
        raise ErrorPago("La venta del evento cerró.")
    if not reserva.esta_vigente(ahora):
        raise ErrorPago("La reserva no está vigente.")
    if unidad.pagos.obtener_pendiente(reserva.identificador) is not None:
        raise ErrorPago("La reserva ya tiene un pago pendiente.")
    return reserva


class ServicioPagarReserva(PagarReserva):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
        generador_codigos: GeneradorCodigos,
        pasarela: PasarelaPago,
        procesar_resultado: ProcesarResultadoPago,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj
        self._generador_codigos = generador_codigos
        self._pasarela = pasarela
        self._procesar_resultado = procesar_resultado

    def ejecutar(self, solicitud: SolicitudPago) -> ResultadoPago:
        with self._crear_unidad_de_trabajo() as unidad:
            reserva = validar_reserva_para_pago(solicitud, unidad, self._reloj)
            pago = Pago(
                identificador=self._generador_codigos.generar(),
                identificador_reserva=reserva.identificador,
                referencia=self._generador_codigos.generar(),
                valor=reserva.valor,
                creacion=self._reloj.ahora(),
            )
            unidad.pagos.agregar(pago)
            unidad.confirmar()

        referencia, estado = self._pasarela.cobrar(pago)
        if estado == EstadoPago.PENDIENTE:
            return ResultadoPago(estado=estado.value)

        resultado = self._procesar_resultado.ejecutar(
            SolicitudProcesarResultadoPago(referencia=referencia, resultado=estado.value)
        )
        if resultado.estado is None:
            raise ErrorPago("No existe un pago con esa referencia.")
        return ResultadoPago(estado=resultado.estado)
