from pathlib import Path
from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.entrada.solicitud_pago import SolicitudPago

if TYPE_CHECKING:
    from hexagono.puertos.entrada.pagar_reserva import PagarReserva


def crear_router_pago(pagar_reserva: "PagarReserva") -> APIRouter:
    router = APIRouter(prefix="/pago")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_pago", response_class=HTMLResponse)
    def formulario(request: Request) -> HTMLResponse:
        return plantillas.TemplateResponse(request=request, name="pago.html")

    @router.post("", name="procesar_pago", response_class=HTMLResponse)
    def pagar(
        request: Request,
        identificador_reserva: Annotated[str, Form()] = "",
        documento: Annotated[str, Form()] = "",
    ) -> HTMLResponse:
        solicitud = SolicitudPago(identificador_reserva=identificador_reserva, documento=documento)
        try:
            resultado = pagar_reserva.ejecutar(solicitud)
        except ErrorPago as error:
            return plantillas.TemplateResponse(
                request=request,
                name="pago.html",
                context={"solicitud": solicitud, "error": str(error)},
                status_code=400,
            )

        return plantillas.TemplateResponse(
            request=request,
            name="pago.html",
            context={"solicitud": solicitud, "resultado": resultado},
        )

    return router
