from dataclasses import dataclass


# Identificador, nombre, fecha, hora de inicio, lugar y venta abierta.
DatosEvento = tuple[str, str, str, str, str, bool]

# Nombre, precio en pesos y cupo disponible.
DatosLocalidad = tuple[str, int, int]


@dataclass
class ResultadoCartelera:
    """Entrega el listado o el detalle que pidió el comprador.

    Ante una solicitud de detalle, evento None indica que no está disponible.
    """

    eventos: tuple[DatosEvento, ...] = ()
    evento: DatosEvento | None = None
    localidades: tuple[DatosLocalidad, ...] = ()
