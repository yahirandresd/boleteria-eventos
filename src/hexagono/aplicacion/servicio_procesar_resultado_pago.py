from collections.abc import Callable

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.entrada.procesar_resultado_pago import ProcesarResultadoPago
from hexagono.puertos.entrada.resultado_procesar_pago import ResultadoProcesarPago
from hexagono.puertos.entrada.solicitud_procesar_resultado_pago import (
    SolicitudProcesarResultadoPago,
)
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioProcesarResultadoPago(ProcesarResultadoPago):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudProcesarResultadoPago) -> ResultadoProcesarPago:
        if solicitud.resultado not in (EstadoPago.APROBADO.value, EstadoPago.RECHAZADO.value):
            raise ErrorPago("El resultado inmediato debe ser aprobado o rechazado.")

        with self._crear_unidad_de_trabajo() as unidad:
            pago = unidad.pagos.obtener_por_referencia(solicitud.referencia)
            if pago is None:
                raise ErrorPago("No existe un pago con esa referencia.")

            reserva = unidad.reservas.obtener_por_identificador(pago.identificador_reserva)
            if reserva is None:
                raise ErrorPago("No existe la reserva del pago.")

            evento = unidad.eventos.obtener_con_bloqueo(reserva.evento.identificador)
            if evento is None:
                raise ErrorPago("No existe el evento de la reserva.")

            # Leer de nuevo tras el bloqueo para ver lo confirmado por otra transacción.
            pago = unidad.pagos.obtener_por_referencia(solicitud.referencia)
            if pago is None:
                raise ErrorPago("No existe un pago con esa referencia.")
            if pago.estado != EstadoPago.PENDIENTE:
                return ResultadoProcesarPago(estado=pago.estado.value)

            ahora = self._reloj.ahora()
            if solicitud.resultado == EstadoPago.RECHAZADO.value:
                pago.rechazar(ahora)
            else:
                reserva = unidad.reservas.obtener_por_identificador(pago.identificador_reserva)
                if reserva is None:
                    raise ErrorPago("No existe la reserva del pago.")
                if not reserva.esta_vigente(ahora) or not evento.esta_a_la_venta(ahora):
                    return ResultadoProcesarPago(estado=pago.estado.value)

                reserva.marcar_pagada(ahora)
                pago.aprobar(ahora)
                unidad.reservas.actualizar_estado(reserva)

            unidad.pagos.actualizar(pago)
            unidad.confirmar()
            return ResultadoProcesarPago(estado=pago.estado.value)
