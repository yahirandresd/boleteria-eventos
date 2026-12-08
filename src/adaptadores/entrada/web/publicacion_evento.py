from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from hexagono.errores.error_publicacion_evento import ErrorPublicacionEvento
from hexagono.puertos.entrada.publicar_evento import PublicarEvento
from hexagono.puertos.entrada.solicitud_publicacion_evento import SolicitudPublicacionEvento


def crear_router_publicacion_evento(publicar_evento: PublicarEvento) -> APIRouter:
    # En la iteración 1 la ruta no exige sesión (DT-08); la sesión llega con CU-12.
    router = APIRouter(prefix="/publicacion-evento")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="pagina_publicacion_evento", response_class=HTMLResponse)
    def pagina(request: Request) -> HTMLResponse:
        return plantillas.TemplateResponse(request=request, name="publicacion_evento.html")

    @router.post("", name="publicar_evento", response_class=HTMLResponse)
    def publicar(
        request: Request,
        identificador_evento: Annotated[str, Form()] = "",
    ) -> HTMLResponse:
        solicitud = SolicitudPublicacionEvento(identificador_evento=identificador_evento)
        try:
            resultado = publicar_evento.ejecutar(solicitud)
        except ErrorPublicacionEvento as error:
            return plantillas.TemplateResponse(
                request=request,
                name="publicacion_evento.html",
                context={"error": str(error)},
                status_code=400,
            )

        return plantillas.TemplateResponse(
            request=request,
            name="publicacion_evento.html",
            context={"resultado": resultado},
        )

    return router
