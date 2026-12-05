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
        nombre = self._requerido(solicitud.nombre, "nombre")
        fecha = self._requerido(solicitud.fecha, "fecha")
        hora = self._requerido(solicitud.hora_inicio, "hora de inicio")
        lugar = self._requerido(solicitud.lugar, "lugar")
        try:
            dia = date.fromisoformat(fecha)
        except ValueError:
            raise ErrorRegistroEvento("La fecha no es válida. Usa AAAA-MM-DD.") from None
        try:
            hora_inicio = time.fromisoformat(hora)
            if hora_inicio.tzinfo is not None:
                raise ValueError
        except ValueError:
            raise ErrorRegistroEvento("La hora de inicio no es válida. Usa HH:MM.") from None

        ahora = self._reloj.ahora()
        evento = Evento.crear(
            identificador=self._generador_codigos.generar(),
            nombre=nombre,
            inicio=datetime.combine(dia, hora_inicio, tzinfo=ahora.tzinfo),
            lugar=lugar,
            localidades=[
                Localidad.crear(nombre=datos.nombre, aforo=datos.aforo, precio=datos.precio)
                for datos in solicitud.localidades
            ],
            ahora=ahora,
        )
        with self._crear_unidad_de_trabajo() as unidad:
            unidad.eventos.agregar(evento)
            unidad.confirmar()

        return ResultadoRegistroEvento(
            identificador_evento=evento.identificador,
            nombre=evento.nombre,
            fecha=evento.inicio.date().isoformat(),
            hora_inicio=evento.inicio.time().isoformat(timespec="minutes"),
            lugar=evento.lugar,
            estado=evento.estado.value,
            localidades=[
                DatosLocalidad(nombre=local.nombre, aforo=local.aforo, precio=local.precio)
                for local in evento.localidades
            ],
        )

    @staticmethod
    def _requerido(valor: str | None, campo: str) -> str:
        limpio = (valor or "").strip()
        if not limpio:
            raise ErrorRegistroEvento(f"Falta el dato requerido: {campo}.")
        return limpio
