from dataclasses import dataclass
from datetime import datetime, timedelta

from hexagono.dominio.comprador import Comprador
from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad


@dataclass
class Reserva:
    identificador: str
    evento: Evento
    localidad: Localidad
    comprador: Comprador
    cantidad: int
    creacion: datetime
    vencimiento: datetime
    estado: EstadoReserva
    valor: int
    descuento_aplicado: bool

    @classmethod
    def crear(
        cls,
        identificador: str,
        evento: Evento,
        localidad: Localidad,
        comprador: Comprador,
        cantidad: int,
        ahora: datetime,
        valor: int,
        descuento_aplicado: bool,
    ) -> "Reserva":
        return cls(
            identificador=identificador,
            evento=evento,
            localidad=localidad,
            comprador=comprador,
            cantidad=cantidad,
            creacion=ahora,
            vencimiento=ahora + timedelta(minutes=10),
            estado=EstadoReserva.VIGENTE,
            valor=valor,
            descuento_aplicado=descuento_aplicado,
        )

    def esta_vigente(self, ahora: datetime) -> bool:
        return self.estado == EstadoReserva.VIGENTE and ahora < self.vencimiento

    def marcar_pagada(self, ahora: datetime) -> None:
        if not self.esta_vigente(ahora) or ahora >= self.evento.inicio:
            raise ValueError("La reserva ya no se puede marcar como pagada.")
        self.estado = EstadoReserva.PAGADA

    def marcar_pagada_tras_vencimiento(self, ahora: datetime) -> None:
        """Aplica una aprobación tardía cuya viabilidad ya se comprobó bajo bloqueo."""
        if (
            self.estado not in (EstadoReserva.VIGENTE, EstadoReserva.VENCIDA)
            or ahora < self.vencimiento
            or not self.evento.esta_a_la_venta(ahora)
        ):
            raise ValueError("La reserva vencida ya no se puede marcar como pagada.")
        self.estado = EstadoReserva.PAGADA

    def anular(self) -> None:
        """Anula una reserva vigente o pagada; conserva las vencidas."""
        if self.estado in (EstadoReserva.VIGENTE, EstadoReserva.PAGADA):
            self.estado = EstadoReserva.ANULADA
