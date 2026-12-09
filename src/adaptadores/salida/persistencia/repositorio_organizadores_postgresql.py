from sqlalchemy import Connection, column, select, table

from hexagono.dominio.organizador import Organizador
from hexagono.puertos.salida.repositorio_organizadores import RepositorioOrganizadores

_organizadores = table(
    "organizadores",
    column("usuario"),
    column("resumen_clave"),
    column("sal"),
)


class RepositorioOrganizadoresPostgresql(RepositorioOrganizadores):
    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def buscar(self, usuario: str) -> Organizador | None:
        fila = self._conexion.execute(
            select(_organizadores).where(_organizadores.c.usuario == usuario)
        ).one_or_none()
        if fila is None:
            return None
        return Organizador(
            usuario=fila.usuario,
            resumen_clave=fila.resumen_clave,
            sal=fila.sal,
        )
