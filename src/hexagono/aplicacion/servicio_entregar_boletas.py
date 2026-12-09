import logging
from collections.abc import Callable

from hexagono.dominio.boleta import Boleta
from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.notificacion import Notificacion
from hexagono.errores.error_emision import ErrorEmision
from hexagono.puertos.entrada.entregar_boletas import EntregarBoletas
from hexagono.puertos.entrada.enviar_avisos import EnviarAvisos
from hexagono.puertos.entrada.resultado_entrega_boletas import ResultadoEntregaBoletas
from hexagono.puertos.entrada.solicitud_entrega_boletas import SolicitudEntregaBoletas
from hexagono.puertos.entrada.solicitud_envio_avisos import SolicitudEnvioAvisos
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.generador_qr import GeneradorQr
from hexagono.puertos.salida.repositorio_boletas import RepositorioBoletas
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo

logger = logging.getLogger(__name__)


class ServicioEntregarBoletas(EntregarBoletas):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        generador_codigos: GeneradorCodigos,
        generador_qr: GeneradorQr,
        enviar_avisos: EnviarAvisos,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._generador_codigos = generador_codigos
        self._generador_qr = generador_qr
        self._enviar_avisos = enviar_avisos

    def emitir(self, solicitud: SolicitudEntregaBoletas) -> ResultadoEntregaBoletas:
        identificador = solicitud.identificador_reserva
        resultado = self._emitir_en_transaccion(identificador)
        if resultado.cantidad_boletas_emitidas:
            self._enviar_avisos.enviar_de_reserva(SolicitudEnvioAvisos(identificador))
        return resultado

    def procesar_pendientes(self) -> None:
        with self._crear_unidad_de_trabajo() as unidad:
            pendientes = unidad.solicitudes_emision.listar_pendientes()

        for identificador in pendientes:
            try:
                self.emitir(SolicitudEntregaBoletas(identificador))
            except ErrorEmision:
                logger.exception("No se obtuvo un código libre. La emisión sigue pendiente.")

    def _emitir_en_transaccion(self, identificador: str) -> ResultadoEntregaBoletas:
        with self._crear_unidad_de_trabajo() as unidad:
            reserva = unidad.reservas.obtener_por_identificador(identificador)
            if reserva is None:
                return ResultadoEntregaBoletas(0, "sin_solicitud")

            evento = unidad.eventos.obtener_con_bloqueo(reserva.evento.identificador)
            if evento is None:
                return ResultadoEntregaBoletas(0, "sin_solicitud")

            estado = unidad.solicitudes_emision.obtener_estado(identificador)
            if estado != "pendiente":
                return ResultadoEntregaBoletas(0, estado or "sin_solicitud")

            reserva = unidad.reservas.obtener_por_identificador(identificador)
            if reserva is None:
                return ResultadoEntregaBoletas(0, "sin_solicitud")
            if reserva.estado == EstadoReserva.ANULADA:
                unidad.solicitudes_emision.marcar_descartada(identificador)
                unidad.confirmar()
                return ResultadoEntregaBoletas(0, "descartada")
            if reserva.estado != EstadoReserva.PAGADA:
                return ResultadoEntregaBoletas(0, "pendiente")

            codigos: list[str] = []
            for _ in range(reserva.cantidad):
                codigos.append(self._generar_codigo_libre(unidad.boletas, codigos))

            qrs = [self._generador_qr.generar(codigo) for codigo in codigos]
            juego = Boleta.crear_juego(reserva, codigos, qrs)
            unidad.boletas.agregar_juego(juego)
            unidad.notificaciones.guardar_si_no_existe(
                Notificacion(
                    tipo="entrega",
                    identificador_reserva=identificador,
                    destinatario=reserva.comprador.correo,
                    contenido="",
                )
            )
            unidad.solicitudes_emision.marcar_completada(identificador)
            unidad.confirmar()
            return ResultadoEntregaBoletas(len(juego), "completada")

    def _generar_codigo_libre(self, repositorio: RepositorioBoletas, codigos: list[str]) -> str:
        for _ in range(3):
            codigo = self._generador_codigos.generar()
            if codigo not in codigos and not repositorio.existe_codigo(codigo):
                return codigo
        raise ErrorEmision("No se pudo obtener un código de boleta único en tres intentos.")
