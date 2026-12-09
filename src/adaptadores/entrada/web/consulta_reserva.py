from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from hexagono.puertos.entrada.consultar_reserva import ConsultarReserva
from hexagono.puertos.entrada.solicitud_consulta_reserva import SolicitudConsultaReserva


def crear_router_consulta_reserva(consultar_reserva: ConsultarReserva) -> APIRouter:
    router = APIRouter(prefix="/consulta-reserva")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_consulta_reserva", response_class=HTMLResponse)
    def formulario(request: Request) -> HTMLResponse:
        return plantillas.TemplateResponse(request=request, name="consulta_reserva.html")

    @router.post("", name="consultar_reserva", response_class=HTMLResponse)
    def consultar(
        request: Request,
        identificador_reserva: Annotated[str, Form()] = "",
        documento: Annotated[str, Form()] = "",
    ) -> HTMLResponse:
        solicitud = SolicitudConsultaReserva(
            identificador_reserva=identificador_reserva,
            documento=documento,
        )
        resultado = consultar_reserva.ejecutar(solicitud)
        return plantillas.TemplateResponse(
            request=request,
            name="consulta_reserva.html",
            context={"resultado": resultado},
        )

    return router
