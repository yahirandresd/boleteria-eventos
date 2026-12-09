from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.sesion_organizador import SesionOrganizador
from hexagono.errores.error_ingreso import ErrorIngreso
from hexagono.puertos.entrada.ingresar_organizador import IngresarOrganizador
from hexagono.puertos.entrada.solicitud_ingreso import SolicitudIngreso


def crear_router_ingreso(
    ingresar_organizador: IngresarOrganizador,
    sesion: SesionOrganizador,
) -> APIRouter:
    router = APIRouter()
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("/ingreso", name="formulario_ingreso", response_class=HTMLResponse)
    def formulario(request: Request) -> Response:
        return plantillas.TemplateResponse(request=request, name="ingreso.html")

    @router.post("/ingreso", name="ingresar_organizador", response_class=HTMLResponse)
    def ingresar(
        request: Request,
        usuario: Annotated[str, Form()] = "",
        contrasena: Annotated[str, Form()] = "",
    ) -> Response:
        solicitud = SolicitudIngreso(usuario=usuario, contrasena=contrasena)
        try:
            resultado = ingresar_organizador.ejecutar(solicitud)
        except ErrorIngreso as error:
            return plantillas.TemplateResponse(
                request=request,
                name="ingreso.html",
                context={"solicitud": {"usuario": usuario}, "error": str(error)},
                status_code=400,
            )

        respuesta = RedirectResponse(url="/publicacion-evento", status_code=303)
        sesion.crear(respuesta, resultado.usuario)
        return respuesta

    @router.post("/salida", name="salir_organizador", response_class=RedirectResponse, status_code=303)
    def salir() -> RedirectResponse:
        respuesta = RedirectResponse(url="/ingreso", status_code=303)
        sesion.borrar(respuesta)
        return respuesta

    return router
