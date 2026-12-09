from itertools import zip_longest

from hexagono.errores.error_registro_evento import ErrorRegistroEvento
from hexagono.puertos.entrada.datos_localidad import DatosLocalidad


def filas_escritas(nombres: list[str], aforos: list[str], precios: list[str]) -> list[dict[str, str]]:
    """Junta los campos repetidos por fila y descarta las filas que quedaron vacías."""
    filas = [
        {"nombre": nombre, "aforo": aforo, "precio": precio}
        for nombre, aforo, precio in zip_longest(nombres, aforos, precios, fillvalue="")
    ]
    return [fila for fila in filas if any(valor.strip() for valor in fila.values())]


def localidad(numero: int, fila: dict[str, str]) -> DatosLocalidad:
    nombre = fila["nombre"].strip()
    if not nombre:
        raise ErrorRegistroEvento(f'Falta el nombre de la localidad {numero}.')
    return DatosLocalidad(
        nombre=nombre,
        aforo=_entero(fila["aforo"], "aforo", nombre),
        precio=_entero(fila["precio"], "precio", nombre),
    )


def _entero(valor: str, campo: str, nombre_localidad: str) -> int:
    if not valor.strip():
        raise ErrorRegistroEvento(f'Falta el {campo} de la localidad "{nombre_localidad}".')
    try:
        return int(valor)
    except ValueError:
        raise ErrorRegistroEvento(
            f'El {campo} de la localidad "{nombre_localidad}" no es válido: debe ser un número entero.'
        ) from None
