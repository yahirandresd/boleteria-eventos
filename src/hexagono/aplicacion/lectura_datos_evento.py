import re
from dataclasses import dataclass
from datetime import date, time

from hexagono.errores.error_registro_evento import ErrorRegistroEvento

FORMATO_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
FORMATO_HORA = re.compile(r"[0-9]{2}:[0-9]{2}")


@dataclass(frozen=True)
class LecturaDatosEvento:
    """Datos del evento ya revisados: sin espacios sobrantes, con la fecha y la hora leídas.

    La comparten el registro (CU-01) y la edición (CU-10), con los mismos mensajes de rechazo.
    """

    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str

    @classmethod
    def leer(
        cls,
        nombre: str | None,
        fecha: str | None,
        hora_inicio: str | None,
        lugar: str | None,
    ) -> "LecturaDatosEvento":
        """Revisa los datos obligatorios y lee la fecha y la hora, o rechaza con ErrorRegistroEvento."""
        datos = {
            "nombre": (nombre or "").strip(),
            "fecha": (fecha or "").strip(),
            "hora de inicio": (hora_inicio or "").strip(),
            "lugar": (lugar or "").strip(),
        }
        for dato, valor in datos.items():
            if not valor:
                raise ErrorRegistroEvento(f'Falta el dato obligatorio "{dato}".')

        return cls(
            nombre=datos["nombre"],
            fecha=cls._leer_fecha(datos["fecha"]),
            hora_inicio=cls._leer_hora(datos["hora de inicio"]),
            lugar=datos["lugar"],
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
