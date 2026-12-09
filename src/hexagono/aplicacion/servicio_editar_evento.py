from collections.abc import Callable
from datetime import datetime

from hexagono.aplicacion.lectura_datos_evento import LecturaDatosEvento
from hexagono.dominio.localidad import Localidad
from hexagono.errores.error_edicion_evento import ErrorEdicionEvento
from hexagono.puertos.entrada.datos_localidad import DatosLocalidad
from hexagono.puertos.entrada.editar_evento import EditarEvento
from hexagono.puertos.entrada.resultado_edicion_evento import ResultadoEdicionEvento
from hexagono.puertos.entrada.solicitud_edicion_evento import SolicitudEdicionEvento
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioEditarEvento(EditarEvento):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudEdicionEvento) -> ResultadoEdicionEvento:
        datos = LecturaDatosEvento.leer(
            nombre=solicitud.nombre,
            fecha=solicitud.fecha,
            hora_inicio=solicitud.hora_inicio,
            lugar=solicitud.lugar,
        )
        localidades = [
            Localidad.crear(nombre=item.nombre, aforo=item.aforo, precio=item.precio)
            for item in solicitud.localidades
        ]

        with self._crear_unidad_de_trabajo() as unidad:
            evento = unidad.eventos.obtener_con_bloqueo(solicitud.identificador_evento)
            if evento is None:
                raise ErrorEdicionEvento("El evento no existe.")

            ahora = self._reloj.ahora()
            evento.editar(
                nombre=datos.nombre,
                inicio=datetime.combine(datos.fecha, datos.hora_inicio, tzinfo=ahora.tzinfo),
                lugar=datos.lugar,
                localidades=localidades,
                ahora=ahora,
            )
            unidad.eventos.actualizar(evento)
            unidad.confirmar()

        return ResultadoEdicionEvento(
            identificador_evento=evento.identificador,
            nombre=evento.nombre,
            fecha=evento.inicio.strftime("%Y-%m-%d"),
            hora_inicio=evento.inicio.strftime("%H:%M"),
            lugar=evento.lugar,
            estado=evento.estado.value,
            localidades=[
                DatosLocalidad(nombre=item.nombre, aforo=item.aforo, precio=item.precio)
                for item in evento.localidades
            ],
        )
