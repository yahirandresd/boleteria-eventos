from pathlib import Path

from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.formulario_localidades import filas_escritas, localidad
from adaptadores.entrada.web.sesion_organizador import SesionOrganizador
from hexagono.errores.error_edicion_evento import ErrorEdicionEvento
from hexagono.errores.error_registro_evento import ErrorRegistroEvento
from hexagono.puertos.entrada.consultar_borradores import ConsultarBorradores
from hexagono.puertos.entrada.editar_evento import EditarEvento
from hexagono.puertos.entrada.solicitud_edicion_evento import SolicitudEdicionEvento


def crear_router_edicion_evento(
    editar_evento: EditarEvento,
    consultar_borradores: ConsultarBorradores,
    sesion: SesionOrganizador,
) -> APIRouter:
    router = APIRouter(prefix="/edicion-evento")
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_edicion_evento", response_class=HTMLResponse)
    def formulario(request: Request, identificador_evento: str = "") -> Response:
        redireccion = sesion.redireccion_si_invalida(request.cookies.get(sesion.NOMBRE_COOKIE))
        if redireccion is not None:
            return redireccion

        borradores = consultar_borradores.ejecutar().borradores
        evento = next(
            (borrador for borrador in borradores if borrador.identificador_evento == identificador_evento),
            None,
        )
        return plantillas.TemplateResponse(
            request=request,
            name="edicion_evento.html",
            context={"evento": evento},
            status_code=404 if evento is None else 200,
        )

    @router.post("", name="editar_evento", response_class=HTMLResponse)
    async def editar(request: Request) -> Response:
        redireccion = sesion.redireccion_si_invalida(request.cookies.get(sesion.NOMBRE_COOKIE))
        if redireccion is not None:
            return redireccion

        # Leer el formulario solo después de comprobar la sesión.
        async with request.form() as formulario:
            identificador_evento = _texto(formulario.get("identificador_evento"))
            nombre = _texto(formulario.get("nombre"))
            fecha = _texto(formulario.get("fecha"))
            hora_inicio = _texto(formulario.get("hora_inicio"))
            lugar = _texto(formulario.get("lugar"))
            filas = filas_escritas(
                [_texto(valor) for valor in formulario.getlist("nombre_localidad")],
                [_texto(valor) for valor in formulario.getlist("aforo_localidad")],
                [_texto(valor) for valor in formulario.getlist("precio_localidad")],
            )

        try:
            solicitud = SolicitudEdicionEvento(
                identificador_evento=identificador_evento,
                nombre=nombre if nombre.strip() else None,
                fecha=fecha if fecha.strip() else None,
                hora_inicio=hora_inicio if hora_inicio.strip() else None,
                lugar=lugar if lugar.strip() else None,
                localidades=[localidad(numero, fila) for numero, fila in enumerate(filas, start=1)],
            )
            resultado = await run_in_threadpool(editar_evento.ejecutar, solicitud)
        except (ErrorRegistroEvento, ErrorEdicionEvento) as error:
            return plantillas.TemplateResponse(
                request=request,
                name="edicion_evento.html",
                context={
                    "solicitud": {
                        "identificador_evento": identificador_evento,
                        "nombre": nombre,
                        "fecha": fecha,
                        "hora_inicio": hora_inicio,
                        "lugar": lugar,
                        "localidades": filas,
                    },
                    "error": str(error),
                },
                status_code=400,
            )

        return plantillas.TemplateResponse(
            request=request,
            name="edicion_evento.html",
            context={"resultado": resultado},
        )

    return router


def _texto(valor: object) -> str:
    return valor if isinstance(valor, str) else ""
