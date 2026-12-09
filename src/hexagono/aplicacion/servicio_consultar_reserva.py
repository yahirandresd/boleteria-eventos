from collections.abc import Callable

from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.puertos.entrada.consultar_reserva import ConsultarReserva
from hexagono.puertos.entrada.resultado_consulta_reserva import ResultadoConsultaReserva
from hexagono.puertos.entrada.solicitud_consulta_reserva import SolicitudConsultaReserva
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioConsultarReserva(ConsultarReserva):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudConsultaReserva) -> ResultadoConsultaReserva:
        identificador = solicitud.identificador_reserva.strip()
        documento = solicitud.documento.strip()
        if not identificador or not documento:
            return ResultadoConsultaReserva()

        with self._crear_unidad_de_trabajo() as unidad:
            reserva = unidad.reservas.obtener_por_identificador(identificador)
            if reserva is None or reserva.comprador.documento != documento:
                return ResultadoConsultaReserva()

            ahora = self._reloj.ahora()
            estado = reserva.estado
            if estado == EstadoReserva.VIGENTE and not reserva.esta_vigente(ahora):
                estado = EstadoReserva.VENCIDA

            pago = unidad.pagos.obtener_ultimo_intento(identificador)
            boletas = (
                unidad.boletas.listar_vigentes_por_reserva(identificador)
                if estado == EstadoReserva.PAGADA
                else []
            )
            return ResultadoConsultaReserva(
                estado_reserva=estado.value,
                estado_pago=pago.estado.value if pago is not None else None,
                vencimiento=reserva.vencimiento.astimezone(ahora.tzinfo).isoformat(),
                boletas=tuple((boleta.codigo, boleta.qr) for boleta in boletas),
            )
