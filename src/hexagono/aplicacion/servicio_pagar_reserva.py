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
