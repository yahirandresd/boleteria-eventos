from collections.abc import Callable
from datetime import timedelta, timezone

from hexagono.dominio.evento import Evento
from hexagono.puertos.entrada.consultar_borradores import ConsultarBorradores
from hexagono.puertos.entrada.datos_localidad import DatosLocalidad
from hexagono.puertos.entrada.resultado_borradores import ResultadoBorradores
from hexagono.puertos.entrada.resultado_registro_evento import ResultadoRegistroEvento
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo

# Hora de Colombia (S-08, America/Bogota): UTC-5 fijo, sin horario de verano.
ZONA_COLOMBIA = timezone(timedelta(hours=-5), "America/Bogota")


class ServicioConsultarBorradores(ConsultarBorradores):
    def __init__(self, crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo]) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo

    def ejecutar(self) -> ResultadoBorradores:
        # Solo lee, sin bloqueo: no confirma; la unidad de trabajo revierte al salir.
        with self._crear_unidad_de_trabajo() as unidad:
            eventos = unidad.eventos.listar_borradores()

        return ResultadoBorradores(borradores=[self._datos_borrador(evento) for evento in eventos])

    @staticmethod
    def _datos_borrador(evento: Evento) -> ResultadoRegistroEvento:
        inicio = evento.inicio.astimezone(ZONA_COLOMBIA)
        return ResultadoRegistroEvento(
            identificador_evento=evento.identificador,
            nombre=evento.nombre,
            fecha=inicio.date().isoformat(),
            hora_inicio=inicio.strftime("%H:%M"),
            lugar=evento.lugar,
            estado=evento.estado.value,
            localidades=[
                DatosLocalidad(nombre=item.nombre, aforo=item.aforo, precio=item.precio)
                for item in evento.localidades
            ],
        )
