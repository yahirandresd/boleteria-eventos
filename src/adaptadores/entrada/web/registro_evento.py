from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.formulario_localidades import filas_escritas, localidad
from hexagono.errores.error_registro_evento import ErrorRegistroEvento
from hexagono.puertos.entrada.registrar_evento import RegistrarEvento
from hexagono.puertos.entrada.solicitud_registro_evento import SolicitudRegistroEvento


def crear_router_registro_evento(registrar_evento: RegistrarEvento) -> APIRouter:
    router = APIRouter(prefix="/registro-evento")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_registro_evento", response_class=HTMLResponse)
    def formulario(request: Request) -> HTMLResponse:
        return plantillas.TemplateResponse(request=request, name="registro_evento.html")

    @router.post("", name="registrar_evento", response_class=HTMLResponse)
    def registrar(
        request: Request,
        nombre: Annotated[str, Form()] = "",
        fecha: Annotated[str, Form()] = "",
        hora_inicio: Annotated[str, Form()] = "",
        lugar: Annotated[str, Form()] = "",
        nombre_localidad: Annotated[list[str], Form()] = [],
        aforo_localidad: Annotated[list[str], Form()] = [],
        precio_localidad: Annotated[list[str], Form()] = [],
    ) -> HTMLResponse:
        filas = filas_escritas(nombre_localidad, aforo_localidad, precio_localidad)
        datos = {"nombre": nombre, "fecha": fecha, "hora_inicio": hora_inicio, "lugar": lugar}
        try:
            solicitud = SolicitudRegistroEvento(
                nombre=_dato(nombre),
                fecha=_dato(fecha),
                hora_inicio=_dato(hora_inicio),
                lugar=_dato(lugar),
                localidades=[localidad(numero, fila) for numero, fila in enumerate(filas, start=1)],
            )
            resultado = registrar_evento.ejecutar(solicitud)
        except ErrorRegistroEvento as error:
            return plantillas.TemplateResponse(
                request=request,
                name="registro_evento.html",
                context={"solicitud": dict(datos, localidades=filas), "error": str(error)},
                status_code=400,
            )

        return plantillas.TemplateResponse(
            request=request,
            name="registro_evento.html",
            context={"resultado": resultado},
        )

    return router


def _dato(valor: str) -> str | None:
    """Un campo vacío llega al caso de uso como dato faltante."""
    return valor if valor.strip() else None
