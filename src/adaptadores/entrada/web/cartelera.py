from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from hexagono.puertos.entrada.consultar_cartelera import ConsultarCartelera
from hexagono.puertos.entrada.solicitud_cartelera import SolicitudCartelera


def crear_router_cartelera(consultar_cartelera: ConsultarCartelera) -> APIRouter:
    router = APIRouter(prefix="/cartelera")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="cartelera", response_class=HTMLResponse)
    def listado(request: Request) -> HTMLResponse:
        resultado = consultar_cartelera.ejecutar(SolicitudCartelera())
        return plantillas.TemplateResponse(
            request=request,
            name="cartelera.html",
            context={"resultado": resultado},
        )

    @router.get("/{identificador_evento}", name="detalle_evento", response_class=HTMLResponse)
    def detalle(request: Request, identificador_evento: str) -> HTMLResponse:
        resultado = consultar_cartelera.ejecutar(
            SolicitudCartelera(identificador_evento=identificador_evento)
        )
        return plantillas.TemplateResponse(
            request=request,
            name="detalle_evento.html",
            context={"resultado": resultado},
            status_code=404 if resultado.evento is None else 200,
        )

    return router
