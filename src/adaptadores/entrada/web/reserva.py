from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from hexagono.errores.error_reserva import ErrorReserva
from hexagono.puertos.entrada.reservar_boletas import ReservarBoletas
from hexagono.puertos.entrada.solicitud_reserva import SolicitudReserva


def crear_router_reserva(reservar_boletas: ReservarBoletas) -> APIRouter:
    router = APIRouter(prefix="/reserva")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_reserva", response_class=HTMLResponse)
    def formulario(request: Request) -> HTMLResponse:
        return plantillas.TemplateResponse(request=request, name="reserva.html")

    @router.post("", name="crear_reserva", response_class=HTMLResponse)
    def reservar(
        request: Request,
        identificador_evento: Annotated[str, Form()] = "",
        nombre_localidad: Annotated[str, Form()] = "",
        cantidad: Annotated[str, Form()] = "",
        documento: Annotated[str, Form()] = "",
        correo: Annotated[str, Form()] = "",
        celular: Annotated[str, Form()] = "",
    ) -> HTMLResponse:
        datos = {
            "identificador_evento": identificador_evento,
            "nombre_localidad": nombre_localidad,
            "documento": documento,
            "correo": correo,
            "celular": celular,
        }
        try:
            solicitud = SolicitudReserva(cantidad=_cantidad_entera(cantidad), **datos)
            resultado = reservar_boletas.ejecutar(solicitud)
        except ErrorReserva as error:
            return plantillas.TemplateResponse(
                request=request,
                name="reserva.html",
                context={"solicitud": dict(datos, cantidad=cantidad), "error": str(error)},
                status_code=400,
            )

        return plantillas.TemplateResponse(
            request=request,
            name="reserva.html",
            context={"resultado": resultado},
        )

    return router


def _cantidad_entera(cantidad: str) -> int:
    try:
        return int(cantidad)
    except ValueError:
        raise ErrorReserva("La cantidad debe ser un número entero entre 1 y 4.") from None
