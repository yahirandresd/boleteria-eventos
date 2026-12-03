from collections.abc import Callable
from dataclasses import dataclass
from importlib import import_module
from inspect import isabstract
from os import getenv
from typing import TypeVar

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from adaptadores.salida.codigos.generador_codigos_seguro import GeneradorCodigosSeguro
from adaptadores.salida.persistencia.unidad_de_trabajo_postgresql import (
    UnidadDeTrabajoPostgresql,
)
from hexagono.puertos.salida.consulta_sia import ConsultaSia
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


@dataclass(frozen=True)
class Adaptadores:
    crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo]
    consulta_sia: ConsultaSia
    reloj: Reloj
    generador_codigos: GeneradorCodigos


Puerto = TypeVar("Puerto")


def cargar_adaptadores() -> Adaptadores:
    load_dotenv()
    consulta_sia = _cargar_adaptador("SIA", ConsultaSia)
    reloj = _cargar_adaptador("RELOJ", Reloj)

    valor_url = _valor_requerido("DATABASE_URL")
    try:
        url = make_url(valor_url)
    except (ArgumentError, ValueError):
        raise ValueError("DATABASE_URL debe ser una URL de PostgreSQL válida.") from None
    if url.drivername not in ("postgresql", "postgresql+psycopg"):
        raise ValueError("DATABASE_URL debe indicar PostgreSQL con psycopg.")

    motor = create_engine(
        url.set(drivername="postgresql+psycopg"), isolation_level="READ COMMITTED"
    )

    def crear_unidad_de_trabajo() -> UnidadDeTrabajo:
        return UnidadDeTrabajoPostgresql(motor)

    return Adaptadores(crear_unidad_de_trabajo, consulta_sia, reloj, GeneradorCodigosSeguro())


def _valor_requerido(variable: str) -> str:
    valor = getenv(variable, "").strip()
    if not valor:
        raise ValueError(f"Falta configurar {variable}.")
    return valor


def _cargar_adaptador(variable: str, puerto: type[Puerto]) -> Puerto:
    ruta = _valor_requerido(variable)
    modulo, separador, nombre = ruta.rpartition(".")
    if not separador or not modulo or not nombre:
        raise ValueError(f"{variable}={ruta!r} debe ser la ruta completa de una clase.")
    try:
        clase = getattr(import_module(modulo), nombre)
    except (ImportError, AttributeError, ValueError) as error:
        raise ValueError(f"No se pudo cargar {variable}={ruta!r}.") from error
    if not isinstance(clase, type) or not issubclass(clase, puerto) or isabstract(clase):
        raise ValueError(f"{variable}={ruta!r} debe implementar {puerto.__name__}.")
    try:
        return clase()
    except TypeError as error:
        raise ValueError(f"No se pudo instanciar {variable}={ruta!r}.") from error
