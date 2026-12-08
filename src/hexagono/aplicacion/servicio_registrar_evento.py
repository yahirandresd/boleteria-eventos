import re
from collections.abc import Callable
from datetime import date, datetime, time

from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad
from hexagono.errores.error_registro_evento import ErrorRegistroEvento
from hexagono.puertos.entrada.datos_localidad import DatosLocalidad
from hexagono.puertos.entrada.registrar_evento import RegistrarEvento
from hexagono.puertos.entrada.resultado_registro_evento import ResultadoRegistroEvento
from hexagono.puertos.entrada.solicitud_registro_evento import SolicitudRegistroEvento
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo

FORMATO_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
FORMATO_HORA = re.compile(r"[0-9]{2}:[0-9]{2}")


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
        datos = {
            "nombre": (solicitud.nombre or "").strip(),
            "fecha": (solicitud.fecha or "").strip(),
            "hora de inicio": (solicitud.hora_inicio or "").strip(),
            "lugar": (solicitud.lugar or "").strip(),
        }
        for dato, valor in datos.items():
            if not valor:
                raise ErrorRegistroEvento(f'Falta el dato obligatorio "{dato}".')

        dia = self._leer_fecha(datos["fecha"])
        hora_inicio = self._leer_hora(datos["hora de inicio"])
        localidades = [
            Localidad.crear(nombre=item.nombre, aforo=item.aforo, precio=item.precio)
            for item in solicitud.localidades
        ]
        ahora = self._reloj.ahora()
        evento = Evento.crear(
            identificador=self._generador_codigos.generar(),
            nombre=datos["nombre"],
            inicio=datetime.combine(dia, hora_inicio, tzinfo=ahora.tzinfo),
            lugar=datos["lugar"],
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

    @staticmethod
    def _leer_fecha(texto: str) -> date:
        """Lee la fecha "AAAA-MM-DD" y rechaza otro formato o un día que no existe."""
        try:
            if not FORMATO_FECHA.fullmatch(texto):
                raise ValueError
            return date.fromisoformat(texto)
        except ValueError:
            raise ErrorRegistroEvento('La "fecha" no es válida: debe tener el formato AAAA-MM-DD.') from None

    @staticmethod
    def _leer_hora(texto: str) -> time:
        """Lee la hora "HH:MM" de 24 horas y rechaza otro formato o una hora que no existe."""
        try:
            if not FORMATO_HORA.fullmatch(texto):
                raise ValueError
            return time.fromisoformat(texto)
        except ValueError:
            raise ErrorRegistroEvento('La "hora de inicio" no es válida: debe tener el formato HH:MM.') from None
