from collections.abc import Callable

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.notificacion import Notificacion
from hexagono.errores.error_mensajeria import ErrorMensajeria
from hexagono.puertos.entrada.enviar_avisos import EnviarAvisos
from hexagono.puertos.entrada.solicitud_envio_avisos import SolicitudEnvioAvisos
from hexagono.puertos.salida.mensaje import Mensaje
from hexagono.puertos.salida.servicio_mensajeria import ServicioMensajeria
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo

_MAXIMO_INTENTOS = 5


class ServicioEnviarAvisos(EnviarAvisos):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        mensajeria: ServicioMensajeria,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._mensajeria = mensajeria

    def enviar_de_reserva(self, solicitud: SolicitudEnvioAvisos) -> None:
        with self._crear_unidad_de_trabajo() as unidad:
            pendientes = unidad.notificaciones.listar_pendientes_por_reserva(
                solicitud.identificador_reserva
            )
        self._enviar(pendientes)

    def procesar_pendientes(self) -> None:
        with self._crear_unidad_de_trabajo() as unidad:
            pendientes = unidad.notificaciones.listar_pendientes()
        self._enviar(pendientes)

    def _enviar(self, pendientes: list[Notificacion]) -> None:
        for pendiente in pendientes:
            with self._crear_unidad_de_trabajo() as unidad:
                aviso = unidad.notificaciones.tomar_pendiente(pendiente)
                if aviso is None or aviso.estado != "pendiente":
                    continue

                mensaje = self._armar_mensaje(unidad, aviso)
                if mensaje is None:
                    continue

                aviso.intentos += 1
                try:
                    self._mensajeria.enviar(mensaje)
                except ErrorMensajeria:
                    if aviso.intentos >= _MAXIMO_INTENTOS:
                        aviso.estado = "atencion_manual"
                else:
                    aviso.estado = "enviada"

                unidad.notificaciones.registrar_intento(aviso)
                unidad.confirmar()

    @staticmethod
    def _armar_mensaje(unidad: UnidadDeTrabajo, aviso: Notificacion) -> Mensaje | None:
        if aviso.tipo == "compra_incumplible":
            return Mensaje(aviso.destinatario, "Estado de tu compra", aviso.contenido)

        reserva = unidad.reservas.obtener_por_identificador(aviso.identificador_reserva)
        if reserva is None:
            return None
        if aviso.tipo == "cancelacion":
            pago = (
                unidad.pagos.obtener_por_referencia(aviso.referencia_pago)
                if aviso.referencia_pago is not None
                else None
            )
            reembolso = "El reembolso está en trámite."
            if pago is not None:
                valor = f"{pago.valor:,}".replace(",", ".")
                if pago.estado == EstadoPago.REEMBOLSADO:
                    reembolso = f"Se reembolsan {valor} pesos."
                else:
                    reembolso = f"El reembolso de {valor} pesos está en trámite."
            return Mensaje(
                destinatario=aviso.destinatario,
                asunto=f"Cancelación de {reserva.evento.nombre}",
                texto=(
                    f"Se canceló {reserva.evento.nombre}. "
                    f"Tus boletas ya no son válidas. {reembolso}"
                ),
            )

        if aviso.tipo != "entrega" or reserva.estado == EstadoReserva.ANULADA:
            return None

        boletas = unidad.boletas.listar_vigentes_por_reserva(reserva.identificador)
        if not boletas:
            return None

        codigos = "\n".join(boleta.codigo for boleta in boletas)
        return Mensaje(
            destinatario=aviso.destinatario,
            asunto=f"Tus boletas para {reserva.evento.nombre}",
            texto=f"Boletas para {reserva.evento.nombre}:\n{codigos}",
            imagenes_adjuntas=tuple((f"{boleta.codigo}.png", boleta.qr) for boleta in boletas),
        )
