from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from importlib import import_module
from inspect import isabstract
from os import getenv
from typing import TypeVar

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from adaptadores.salida.codigos.generador_codigos_seguro import GeneradorCodigosSeguro
from adaptadores.salida.pagos.enrutador_pasarelas import EnrutadorPasarelas
from adaptadores.salida.pagos.pasarela_simulada import PasarelaSimulada
from adaptadores.salida.pagos.registro_reembolsos_simulados import RegistroReembolsosSimulados
from adaptadores.salida.persistencia.repositorio_organizadores_postgresql import (
    RepositorioOrganizadoresPostgresql,
)
from adaptadores.salida.persistencia.unidad_de_trabajo_postgresql import (
    UnidadDeTrabajoPostgresql,
)
from adaptadores.salida.qr.generador_qr_imagen import GeneradorQrImagen
from hexagono.puertos.salida.consulta_sia import ConsultaSia
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.generador_qr import GeneradorQr
from hexagono.puertos.salida.pasarela_pago import PasarelaPago
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.repositorio_organizadores import RepositorioOrganizadores
from hexagono.puertos.salida.servicio_mensajeria import ServicioMensajeria
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo
from hexagono.puertos.salida.verificador_clave import VerificadorClave


MENSAJERIA_PREDETERMINADA = (
    "adaptadores.salida.mensajeria.mensajeria_consola.MensajeriaConsola"
)

MARCADOR_CLAVE_SESION = "CAMBIAR-POR-UN-SECRETO-PROPIO"


@dataclass(frozen=True)
class Adaptadores:
    crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo]
    consulta_sia: ConsultaSia
    reloj: Reloj
    generador_codigos: GeneradorCodigos
    motor: Engine
    servicio_mensajeria: ServicioMensajeria
    generador_qr: GeneradorQr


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

    ruta_mensajeria = getenv("MENSAJERIA", MENSAJERIA_PREDETERMINADA).strip()
    servicio_mensajeria = _instanciar_adaptador(
        "MENSAJERIA", ruta_mensajeria, ServicioMensajeria
    )

    motor = create_engine(
        url.set(drivername="postgresql+psycopg"), isolation_level="READ COMMITTED"
    )

    def crear_unidad_de_trabajo() -> UnidadDeTrabajo:
        return UnidadDeTrabajoPostgresql(motor)

    return Adaptadores(
        crear_unidad_de_trabajo=crear_unidad_de_trabajo,
        consulta_sia=consulta_sia,
        reloj=reloj,
        generador_codigos=GeneradorCodigosSeguro(),
        motor=motor,
        servicio_mensajeria=servicio_mensajeria,
        generador_qr=GeneradorQrImagen(),
    )


def cargar_pasarela_pago(motor: Engine) -> PasarelaPago:
    """Carga PASARELAS como rutas de clase separadas por coma."""
    load_dotenv()
    rutas = [ruta.strip() for ruta in _valor_requerido("PASARELAS").split(",")]
    if any(not ruta for ruta in rutas):
        raise ValueError("PASARELAS contiene una ruta vacía.")
    if len(set(rutas)) != len(rutas):
        raise ValueError("PASARELAS contiene una ruta repetida.")

    activa = _valor_requerido("PASARELA_ACTIVA")
    if activa not in rutas:
        raise ValueError("PASARELA_ACTIVA debe figurar en PASARELAS.")

    pasarelas = {ruta: _instanciar_adaptador("PASARELAS", ruta, PasarelaPago) for ruta in rutas}
    registro_reembolsos = RegistroReembolsosSimulados(motor)
    for pasarela in pasarelas.values():
        if isinstance(pasarela, PasarelaSimulada):
            pasarela.configurar_registro_reembolsos(registro_reembolsos)
    return EnrutadorPasarelas(pasarelas, activa, motor)


def cargar_clave_sesion() -> str:
    """Carga la clave de firma al iniciar la administración del organizador."""
    load_dotenv()
    clave = _valor_requerido("CLAVE_SESION")
    if clave == MARCADOR_CLAVE_SESION:
        raise ValueError("CLAVE_SESION debe reemplazar el marcador por un secreto propio.")
    if len(clave) < 32:
        raise ValueError("CLAVE_SESION debe tener al menos 32 caracteres.")
    return clave


def cargar_verificador_clave() -> VerificadorClave:
    from adaptadores.salida.claves.verificador_clave_scrypt import VerificadorClaveScrypt

    return VerificadorClaveScrypt()


@contextmanager
def crear_repositorio_organizadores(motor: Engine) -> Iterator[RepositorioOrganizadores]:
    """Crea el repositorio con una conexión de lectura para cada uso."""
    with motor.connect() as conexion:
        yield RepositorioOrganizadoresPostgresql(conexion)


def _valor_requerido(variable: str) -> str:
    valor = getenv(variable, "").strip()
    if not valor:
        raise ValueError(f"Falta configurar {variable}.")
    return valor


def _cargar_adaptador(variable: str, puerto: type[Puerto]) -> Puerto:
    return _instanciar_adaptador(variable, _valor_requerido(variable), puerto)


def _instanciar_adaptador(variable: str, ruta: str, puerto: type[Puerto]) -> Puerto:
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
