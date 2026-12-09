from collections.abc import Callable
from datetime import datetime

from hexagono.aplicacion.lectura_datos_evento import LecturaDatosEvento
from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad
from hexagono.puertos.entrada.datos_localidad import DatosLocalidad
from hexagono.puertos.entrada.registrar_evento import RegistrarEvento
from hexagono.puertos.entrada.resultado_registro_evento import ResultadoRegistroEvento
from hexagono.puertos.entrada.solicitud_registro_evento import SolicitudRegistroEvento
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class ServicioRegistrarEvento(RegistrarEvento):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        reloj: Reloj,
        generador_codigos: GeneradorCodigos,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._reloj = reloj
        self._generador_codigos = generador_codigos

    def ejecutar(self, solicitud: SolicitudRegistroEvento) -> ResultadoRegistroEvento:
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
        ahora = self._reloj.ahora()
        evento = Evento.crear(
            identificador=self._generador_codigos.generar(),
            nombre=datos.nombre,
            inicio=datetime.combine(datos.fecha, datos.hora_inicio, tzinfo=ahora.tzinfo),
            lugar=datos.lugar,
            localidades=localidades,
            ahora=ahora,
        )

        with self._crear_unidad_de_trabajo() as unidad:
            unidad.eventos.agregar(evento)
            unidad.confirmar()

        return ResultadoRegistroEvento(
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
