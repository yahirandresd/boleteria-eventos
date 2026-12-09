from hexagono.errores.error_ingreso import ErrorIngreso
from hexagono.puertos.entrada.ingresar_organizador import IngresarOrganizador
from hexagono.puertos.entrada.resultado_ingreso import ResultadoIngreso
from hexagono.puertos.entrada.solicitud_ingreso import SolicitudIngreso
from hexagono.puertos.salida.repositorio_organizadores import RepositorioOrganizadores
from hexagono.puertos.salida.verificador_clave import VerificadorClave


class ServicioIngresarOrganizador(IngresarOrganizador):
    def __init__(
        self,
        repositorio_organizadores: RepositorioOrganizadores,
        verificador_clave: VerificadorClave,
    ) -> None:
        self._repositorio_organizadores = repositorio_organizadores
        self._verificador_clave = verificador_clave

    def ejecutar(self, solicitud: SolicitudIngreso) -> ResultadoIngreso:
        if not solicitud.usuario or not solicitud.contrasena:
            raise ErrorIngreso()

        organizador = self._repositorio_organizadores.buscar(solicitud.usuario)
        if organizador is None:
            raise ErrorIngreso()

        if not self._verificador_clave.coincide(
            solicitud.contrasena, organizador.resumen_clave, organizador.sal
        ):
            raise ErrorIngreso()

        return ResultadoIngreso(usuario=organizador.usuario)
