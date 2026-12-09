from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.formulario_localidades import filas_escritas, localidad
from adaptadores.entrada.web.sesion_organizador import SesionOrganizador
from hexagono.errores.error_registro_evento import ErrorRegistroEvento
from hexagono.puertos.entrada.registrar_evento import RegistrarEvento
from hexagono.puertos.entrada.solicitud_registro_evento import SolicitudRegistroEvento


def crear_router_registro_evento(
    registrar_evento: RegistrarEvento,
    sesion: SesionOrganizador | None = None,
) -> APIRouter:
    # La sesión es opcional solo hasta que main.py la componga (T-26); entonces paga DT-08.

    def exigir_sesion(request: Request) -> None:
        """Corta con el 303 al ingreso antes de validar el formulario y de llamar al caso de uso."""
        if sesion is None:
            return
        cookie = request.cookies.get(SesionOrganizador.NOMBRE_COOKIE)
        if redireccion := sesion.redireccion_si_invalida(cookie):
            raise HTTPException(
                redireccion.status_code, headers={"Location": redireccion.headers["location"]}
            )

    router = APIRouter(prefix="/registro-evento", dependencies=[Depends(exigir_sesion)])
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    @router.get("", name="formulario_registro_evento", response_class=HTMLResponse)
    def formulario(request: Request) -> Response:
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
    ) -> Response:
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
