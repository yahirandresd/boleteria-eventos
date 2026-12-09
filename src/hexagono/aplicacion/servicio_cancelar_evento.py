import logging
from collections import defaultdict
from collections.abc import Callable

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.evento import Evento
from hexagono.dominio.notificacion import Notificacion
from hexagono.dominio.pago import Pago
from hexagono.dominio.reserva import Reserva
from hexagono.errores.error_cancelacion_evento import ErrorCancelacionEvento
from hexagono.puertos.entrada.cancelar_evento import CancelarEvento
from hexagono.puertos.entrada.enviar_avisos import EnviarAvisos
from hexagono.puertos.entrada.resultado_cancelacion_evento import ResultadoCancelacionEvento
from hexagono.puertos.entrada.solicitud_cancelacion_evento import SolicitudCancelacionEvento
from hexagono.puertos.entrada.solicitud_envio_avisos import SolicitudEnvioAvisos
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


logger = logging.getLogger(__name__)


class ServicioCancelarEvento(CancelarEvento):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
        reembolsar: Callable[[str], bool],
        enviar_avisos: EnviarAvisos,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj
        self._reembolsar = reembolsar
        self._enviar_avisos = enviar_avisos

    def ejecutar(self, solicitud: SolicitudCancelacionEvento) -> ResultadoCancelacionEvento:
        evento, referencias_por_reserva = self._cancelar_en_transaccion(
            solicitud.identificador_evento
        )
        reembolsos_solicitados = 0
        reembolsos_pendientes = 0
        for identificador_reserva, referencias in referencias_por_reserva.items():
            for referencia in referencias:
                reembolsos_solicitados += 1
                try:
                    reembolsado = self._reembolsar(referencia)
                except Exception:
                    logger.exception("Falló el reembolso de %s tras cancelar el evento.", referencia)
                    reembolsado = False
                if not reembolsado:
                    reembolsos_pendientes += 1

            try:
                self._enviar_avisos.enviar_de_reserva(SolicitudEnvioAvisos(identificador_reserva))
            except Exception:
                logger.exception("Falló el envío de avisos de la reserva %s.", identificador_reserva)

        return ResultadoCancelacionEvento(
            identificador_evento=evento.identificador,
            nombre=evento.nombre,
            estado=evento.estado.value,
            reembolsos_solicitados=reembolsos_solicitados,
            reembolsos_pendientes=reembolsos_pendientes,
        )

    def _cancelar_en_transaccion(
        self, identificador_evento: str
    ) -> tuple[Evento, dict[str, list[str]]]:
        with self._crear_unidad_de_trabajo() as unidad:
            evento = unidad.eventos.obtener_con_bloqueo(identificador_evento)
            if evento is None:
                raise ErrorCancelacionEvento("El evento no existe.")

            ahora = self._reloj.ahora()
            evento.cancelar(ahora)
            unidad.eventos.actualizar_estado(evento)

            pagos_aprobados: dict[str, list[Pago]] = defaultdict(list)
            for pago in unidad.pagos.listar_por_evento(identificador_evento):
                if pago.estado == EstadoPago.APROBADO:
                    pagos_aprobados[pago.identificador_reserva].append(pago)

            referencias_por_reserva: dict[str, list[str]] = {}
            for reserva in unidad.reservas.listar_por_evento(identificador_evento):
                estaba_pagada = reserva.estado == EstadoReserva.PAGADA
                if not estaba_pagada and not reserva.esta_vigente(ahora):
                    continue

                reserva.anular()
                unidad.reservas.actualizar_estado(reserva)
                if estaba_pagada:
                    referencias_por_reserva[reserva.identificador] = (
                        self._cancelar_compra(unidad, reserva, pagos_aprobados[reserva.identificador])
                    )

            unidad.confirmar()
        return evento, referencias_por_reserva

    @staticmethod
    def _cancelar_compra(
        unidad: UnidadDeTrabajo, reserva: Reserva, pagos_aprobados: list[Pago]
    ) -> list[str]:
        for boleta in unidad.boletas.listar_vigentes_por_reserva(reserva.identificador):
            boleta.anular()
            unidad.boletas.actualizar_estado(boleta)

        for pago in pagos_aprobados:
            pago.marcar_reembolso_pendiente()
            unidad.pagos.actualizar(pago)

        unidad.notificaciones.guardar_si_no_existe(
            Notificacion(
                tipo="cancelacion",
                identificador_reserva=reserva.identificador,
                referencia_pago=pagos_aprobados[0].referencia if pagos_aprobados else None,
                destinatario=reserva.comprador.correo,
                contenido="",
            )
        )
        unidad.notificaciones.descartar_entrega_pendiente(reserva.identificador)
        return [pago.referencia for pago in pagos_aprobados]
