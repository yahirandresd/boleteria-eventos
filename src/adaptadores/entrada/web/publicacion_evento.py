from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.sesion_organizador import SesionOrganizador
from hexagono.errores.error_publicacion_evento import ErrorPublicacionEvento
from hexagono.puertos.entrada.consultar_borradores import ConsultarBorradores
from hexagono.puertos.entrada.publicar_evento import PublicarEvento
from hexagono.puertos.entrada.resultado_publicacion_evento import ResultadoPublicacionEvento
from hexagono.puertos.entrada.solicitud_publicacion_evento import SolicitudPublicacionEvento


def crear_router_publicacion_evento(
    publicar_evento: PublicarEvento,
    consultar_borradores: ConsultarBorradores | None = None,
    sesion: SesionOrganizador | None = None,
) -> APIRouter:
    # T-26 conecta la sesión y la consulta en main.py.
    if (consultar_borradores is None) != (sesion is None):
        raise ValueError("La publicación requiere configurar juntas la sesión y la consulta de borradores.")

    def exigir_sesion(request: Request) -> str | None:
        if sesion is None:
            return None
        usuario = sesion.usuario_de(request.cookies.get(sesion.NOMBRE_COOKIE))
        if usuario is None:
            raise HTTPException(status_code=303, headers={"Location": "/ingreso"})
        return usuario

    router = APIRouter(prefix="/publicacion-evento")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    def pantalla(
        request: Request,
        usuario: str | None,
        *,
        resultado: ResultadoPublicacionEvento | None = None,
        error: str | None = None,
    ) -> Response:
        borradores = (
            consultar_borradores.ejecutar().borradores
            if consultar_borradores is not None
            else []
        )
        return plantillas.TemplateResponse(
            request=request,
            name="publicacion_evento.html",
            context={
                "borradores": borradores,
                "usuario_sesion": usuario,
                "resultado": resultado,
                "error": error,
            },
            status_code=400 if error is not None else 200,
        )

    def publicar_y_mostrar(
        request: Request, usuario: str | None, identificador_evento: str
    ) -> Response:
        solicitud = SolicitudPublicacionEvento(identificador_evento=identificador_evento)
        try:
            resultado = publicar_evento.ejecutar(solicitud)
        except ErrorPublicacionEvento as error:
            return pantalla(request, usuario, error=str(error))
        return pantalla(request, usuario, resultado=resultado)

    @router.get("", name="pagina_publicacion_evento", response_class=HTMLResponse)
    def pagina(
        request: Request, usuario: Annotated[str | None, Depends(exigir_sesion)]
    ) -> Response:
        return pantalla(request, usuario)

    @router.post("", name="publicar_evento", response_class=HTMLResponse)
    async def publicar(
        request: Request, usuario: Annotated[str | None, Depends(exigir_sesion)]
    ) -> Response:
        async with request.form() as formulario:
            valor = formulario.get("identificador_evento")
            identificador_evento = valor if isinstance(valor, str) else ""
        return await run_in_threadpool(publicar_y_mostrar, request, usuario, identificador_evento)

    return router
