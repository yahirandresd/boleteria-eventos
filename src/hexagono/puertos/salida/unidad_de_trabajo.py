from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from hexagono.puertos.salida.repositorio_boletas import RepositorioBoletas
    from hexagono.puertos.salida.repositorio_eventos import RepositorioEventos
    from hexagono.puertos.salida.repositorio_notificaciones import RepositorioNotificaciones
    from hexagono.puertos.salida.repositorio_pagos import RepositorioPagos
    from hexagono.puertos.salida.repositorio_reservas import RepositorioReservas
    from hexagono.puertos.salida.repositorio_solicitudes_emision import RepositorioSolicitudesEmision


class UnidadDeTrabajo(ABC):
    boletas: RepositorioBoletas
    eventos: RepositorioEventos
    reservas: RepositorioReservas
    pagos: RepositorioPagos
    notificaciones: RepositorioNotificaciones
    solicitudes_emision: RepositorioSolicitudesEmision

    @abstractmethod
    def __enter__(self) -> UnidadDeTrabajo:
        """Abre la transaccion y prepara los repositorios que la comparten."""
        raise NotImplementedError

    @abstractmethod
    def __exit__(
        self,
        tipo_error: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        """Revierte si no se confirmo y libera los recursos de la transaccion."""
        raise NotImplementedError

    @abstractmethod
    def confirmar(self) -> None:
        """Confirma los cambios de los repositorios en la misma transaccion."""
        raise NotImplementedError
