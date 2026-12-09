from collections.abc import Callable
from datetime import timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.sesion_organizador import SesionOrganizador
from hexagono.dominio.evento import Evento
from hexagono.errores.error_cancelacion_evento import ErrorCancelacionEvento
from hexagono.puertos.entrada.cancelar_evento import CancelarEvento
from hexagono.puertos.entrada.solicitud_cancelacion_evento import SolicitudCancelacionEvento


_ZONA_COLOMBIA = timezone(timedelta(hours=-5), "America/Bogota")


def crear_router_cancelacion_evento(
    cancelar_evento: CancelarEvento,
    obtener_evento: Callable[[str], Evento | None],
    sesion: SesionOrganizador,
) -> APIRouter:
    router = APIRouter(prefix="/cancelacion-evento")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_cancelacion_evento", response_class=HTMLResponse)
    def formulario(request: Request, identificador_evento: str = "") -> Response:
        redireccion = sesion.redireccion_si_invalida(request.cookies.get(sesion.NOMBRE_COOKIE))
        if redireccion is not None:
            return redireccion

        identificador_evento = identificador_evento.strip()
        if not identificador_evento:
            return plantillas.TemplateResponse(request=request, name="cancelacion_evento.html")

        evento = obtener_evento(identificador_evento)
        if evento is None:
            return plantillas.TemplateResponse(
                request=request,
                name="cancelacion_evento.html",
                context={"error": "El evento no existe."},
                status_code=404,
            )

        inicio = evento.inicio.astimezone(_ZONA_COLOMBIA)
        return plantillas.TemplateResponse(
            request=request,
            name="cancelacion_evento.html",
            context={
                "evento": {
                    "identificador_evento": evento.identificador,
                    "nombre": evento.nombre,
                    "fecha": inicio.date().isoformat(),
                    "hora_inicio": inicio.strftime("%H:%M"),
                    "lugar": evento.lugar,
                }
            },
        )

    @router.post("", name="cancelar_evento", response_class=HTMLResponse)
    async def cancelar(request: Request) -> Response:
        redireccion = sesion.redireccion_si_invalida(request.cookies.get(sesion.NOMBRE_COOKIE))
        if redireccion is not None:
            return redireccion

        async with request.form() as datos:
            codigo = datos.get("identificador_evento")
            confirmacion = datos.get("confirmacion")

        identificador_evento = codigo.strip() if isinstance(codigo, str) else ""
        if not identificador_evento:
            return RedirectResponse(url="/cancelacion-evento", status_code=303)
        if confirmacion != "si":
            consulta = urlencode({"identificador_evento": identificador_evento})
            return RedirectResponse(url=f"/cancelacion-evento?{consulta}", status_code=303)

        try:
            resultado = await run_in_threadpool(
                cancelar_evento.ejecutar,
                SolicitudCancelacionEvento(identificador_evento=identificador_evento),
            )
        except ErrorCancelacionEvento as error:
            return plantillas.TemplateResponse(
                request=request,
                name="cancelacion_evento.html",
                context={"error": str(error)},
                status_code=400,
            )

        return plantillas.TemplateResponse(
            request=request,
            name="cancelacion_evento.html",
            context={"resultado": resultado},
        )

    return router
