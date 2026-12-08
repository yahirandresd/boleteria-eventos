from collections.abc import Iterable
from datetime import datetime

from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad
from hexagono.dominio.reserva import Reserva
from hexagono.errores.error_reserva import ErrorReserva


def validar_cupo_y_limite(
    localidad: Localidad,
    cantidad: int,
    documento: str,
    reservas: Iterable[Reserva],
    ahora: datetime,
) -> bool:
    """Valida cupo y límite, y devuelve si el descuento ya está comprometido."""
    activas = [
        reserva
        for reserva in reservas
        if reserva.estado == EstadoReserva.PAGADA or reserva.esta_vigente(ahora)
    ]
    if cantidad > localidad.cupo_disponible(activas, ahora):
        raise ErrorReserva("No hay cupo suficiente en la localidad.")

    del_comprador = [
        reserva for reserva in activas if reserva.comprador.documento == documento
    ]
    if sum(reserva.cantidad for reserva in del_comprador) + cantidad > 4:
        raise ErrorReserva("El documento supera el límite de 4 boletas en el evento.")
    return any(reserva.descuento_aplicado for reserva in del_comprador)


def compra_tardia_viable(
    reserva: Reserva,
    evento_bloqueado: Evento,
    reservas_del_evento: Iterable[Reserva],
    ahora: datetime,
) -> bool:
    """Evalúa la compra original con datos leídos bajo el bloqueo del evento."""
    if (
        reserva.estado not in (EstadoReserva.VIGENTE, EstadoReserva.VENCIDA)
        or ahora < reserva.vencimiento
        or not evento_bloqueado.esta_a_la_venta(ahora)
    ):
        return False

    localidad = next(
        (item for item in evento_bloqueado.localidades if item.nombre == reserva.localidad.nombre),
        None,
    )
    if localidad is None:
        return False

    try:
        descuento_comprometido = validar_cupo_y_limite(
            localidad,
            reserva.cantidad,
            reserva.comprador.documento,
            (
                otra for otra in reservas_del_evento
                if otra.identificador != reserva.identificador
            ),
            ahora,
        )
    except ErrorReserva:
        return False
    return not (reserva.descuento_aplicado and descuento_comprometido)
