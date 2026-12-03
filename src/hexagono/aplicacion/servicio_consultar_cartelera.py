from collections.abc import Callable
from datetime import datetime

from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.evento import Evento
from hexagono.puertos.entrada.consultar_cartelera import ConsultarCartelera
from hexagono.puertos.entrada.resultado_cartelera import DatosEvento, ResultadoCartelera
from hexagono.puertos.entrada.solicitud_cartelera import SolicitudCartelera
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioConsultarCartelera(ConsultarCartelera):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudCartelera) -> ResultadoCartelera:
        ahora = self._reloj.ahora()
        with self._crear_unidad_de_trabajo() as unidad:
            if solicitud.identificador_evento is None:
                eventos = unidad.eventos.listar_publicados()
                return ResultadoCartelera(
                    eventos=tuple(self._datos_evento(evento, ahora) for evento in eventos)
                )

            evento = unidad.eventos.obtener(solicitud.identificador_evento)
            if evento is None or evento.estado != EstadoEvento.PUBLICADO:
                return ResultadoCartelera()

            reservas = unidad.reservas.listar_por_evento(evento.identificador)
            return ResultadoCartelera(
                evento=self._datos_evento(evento, ahora),
                localidades=tuple(
                    (localidad.nombre, localidad.precio, localidad.cupo_disponible(reservas, ahora))
                    for localidad in evento.localidades
                ),
            )

    @staticmethod
    def _datos_evento(evento: Evento, ahora: datetime) -> DatosEvento:
        inicio = evento.inicio.astimezone(ahora.tzinfo)
        return (
            evento.identificador,
            evento.nombre,
            inicio.date().isoformat(),
            inicio.strftime("%H:%M"),
            evento.lugar,
            evento.esta_a_la_venta(ahora),
        )
