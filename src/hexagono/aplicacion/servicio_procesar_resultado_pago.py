from collections.abc import Callable

from hexagono.aplicacion.elegibilidad_reserva import compra_tardia_viable
from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.notificacion import Notificacion
from hexagono.dominio.pago import Pago
from hexagono.dominio.reserva import Reserva
from hexagono.errores.error_emision import ErrorEmision
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.entrada.entregar_boletas import EntregarBoletas
from hexagono.puertos.entrada.enviar_avisos import EnviarAvisos
from hexagono.puertos.entrada.procesar_resultado_pago import ProcesarResultadoPago
from hexagono.puertos.entrada.resultado_procesar_pago import ResultadoProcesarPago
from hexagono.puertos.entrada.solicitud_entrega_boletas import SolicitudEntregaBoletas
from hexagono.puertos.entrada.solicitud_envio_avisos import SolicitudEnvioAvisos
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
        reembolsar: Callable[[str], bool] | None = None,
        enviar_avisos: EnviarAvisos | None = None,
        entregar_boletas: EntregarBoletas | None = None,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj
        self._reembolsar = reembolsar
        self._enviar_avisos = enviar_avisos
        self._entregar_boletas = entregar_boletas

    def ejecutar(self, solicitud: SolicitudProcesarResultadoPago) -> ResultadoProcesarPago:
        resultado = self._aplicar(solicitud)
        if self._entregar_boletas is not None and resultado.reserva_con_emision is not None:
            try:
                self._entregar_boletas.emitir(SolicitudEntregaBoletas(resultado.reserva_con_emision))
            except ErrorEmision:
                # La solicitud confirmada sigue disponible para la recuperación periódica.
                pass

        if not resultado.reembolso_registrado:
            return resultado

        reembolsado = self._reembolsar is not None and self._reembolsar(solicitud.referencia)
        if self._enviar_avisos is not None and resultado.reserva_con_aviso is not None:
            self._enviar_avisos.enviar_de_reserva(SolicitudEnvioAvisos(resultado.reserva_con_aviso))

        if reembolsado:
            return ResultadoProcesarPago(estado=EstadoPago.REEMBOLSADO.value)
        return resultado

    def _aplicar(self, solicitud: SolicitudProcesarResultadoPago) -> ResultadoProcesarPago:
        if solicitud.resultado not in (EstadoPago.APROBADO.value, EstadoPago.RECHAZADO.value):
            raise ErrorPago("El resultado debe ser aprobado o rechazado.")

        with self._crear_unidad_de_trabajo() as unidad:
            pago = unidad.pagos.obtener_por_referencia(solicitud.referencia)
            if pago is None:
                return ResultadoProcesarPago(estado=None)

            reserva = unidad.reservas.obtener_por_identificador(pago.identificador_reserva)
            if reserva is None:
                raise ErrorPago("No existe la reserva del pago.")

            evento = unidad.eventos.obtener_con_bloqueo(reserva.evento.identificador)
            if evento is None:
                raise ErrorPago("No existe el evento de la reserva.")

            # Leer de nuevo tras el bloqueo para ver lo confirmado por otra transacción.
            pago = unidad.pagos.obtener_por_referencia(solicitud.referencia)
            if pago is None:
                return ResultadoProcesarPago(estado=None)
            if (
                pago.estado == EstadoPago.RECHAZADO
                and solicitud.resultado == EstadoPago.APROBADO.value
            ):
                return self._registrar_reembolso(unidad, pago, reserva)
            if pago.estado != EstadoPago.PENDIENTE:
                return ResultadoProcesarPago(estado=pago.estado.value)

            ahora = self._reloj.ahora()
            if solicitud.resultado == EstadoPago.RECHAZADO.value:
                pago.rechazar(ahora)
            else:
                reserva = unidad.reservas.obtener_por_identificador(pago.identificador_reserva)
                if reserva is None:
                    raise ErrorPago("No existe la reserva del pago.")
                if reserva.esta_vigente(ahora) and evento.esta_a_la_venta(ahora):
                    reserva.marcar_pagada(ahora)
                elif compra_tardia_viable(
                    reserva,
                    evento,
                    unidad.reservas.listar_por_evento(evento.identificador),
                    ahora,
                ):
                    reserva.marcar_pagada_tras_vencimiento(ahora)
                else:
                    return self._registrar_reembolso(unidad, pago, reserva)

                pago.aprobar(ahora)
                unidad.reservas.actualizar_estado(reserva)

            unidad.pagos.actualizar(pago)
            reserva_con_emision = None
            if pago.estado == EstadoPago.APROBADO:
                if unidad.solicitudes_emision.registrar_pendiente(
                    pago.identificador_reserva, pago.referencia
                ):
                    reserva_con_emision = pago.identificador_reserva
            unidad.confirmar()
            return ResultadoProcesarPago(
                estado=pago.estado.value, reserva_con_emision=reserva_con_emision
            )

    @staticmethod
    def _registrar_reembolso(
        unidad: UnidadDeTrabajo, pago: Pago, reserva: Reserva
    ) -> ResultadoProcesarPago:
        pago.marcar_reembolso_pendiente()
        unidad.pagos.actualizar(pago)
        unidad.notificaciones.guardar_si_no_existe(
            Notificacion(
                tipo="compra_incumplible",
                identificador_reserva=reserva.identificador,
                referencia_pago=pago.referencia,
                destinatario=reserva.comprador.correo,
                contenido="La compra no se puede cumplir. El reembolso está en trámite.",
            )
        )
        unidad.confirmar()
        return ResultadoProcesarPago(
            estado=pago.estado.value,
            reembolso_registrado=True,
            reserva_con_aviso=reserva.identificador,
        )
