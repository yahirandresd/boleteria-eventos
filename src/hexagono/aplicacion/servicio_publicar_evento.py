from collections.abc import Callable

from hexagono.errores.error_publicacion_evento import ErrorPublicacionEvento
from hexagono.puertos.entrada.publicar_evento import PublicarEvento
from hexagono.puertos.entrada.resultado_publicacion_evento import ResultadoPublicacionEvento
from hexagono.puertos.entrada.solicitud_publicacion_evento import SolicitudPublicacionEvento
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioPublicarEvento(PublicarEvento):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudPublicacionEvento) -> ResultadoPublicacionEvento:
        with self._crear_unidad_de_trabajo() as unidad:
            evento = unidad.eventos.obtener_con_bloqueo(solicitud.identificador_evento)
            if evento is None:
                raise ErrorPublicacionEvento("El evento no existe.")

            evento.publicar(self._reloj.ahora())
            unidad.eventos.actualizar_estado(evento)
            unidad.confirmar()

        return ResultadoPublicacionEvento(
            identificador_evento=evento.identificador,
            nombre=evento.nombre,
            estado=evento.estado.value,
        )
