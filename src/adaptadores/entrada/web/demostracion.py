from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from adaptadores.entrada.web.sesion_organizador import SesionOrganizador


def crear_router_demostracion(
    ahora: Callable[[], datetime],
    adelantar_hasta: Callable[[datetime], None],
    sesion: SesionOrganizador | None = None,
) -> APIRouter:
    # La sesión es opcional solo hasta que main.py la componga (T-26).

    def exigir_sesion(request: Request) -> None:
        """Corta con el 303 al ingreso antes de validar el formulario y de tocar el reloj."""
        if sesion is None:
            return
        cookie = request.cookies.get(SesionOrganizador.NOMBRE_COOKIE)
        if redireccion := sesion.redireccion_si_invalida(cookie):
            raise HTTPException(
                redireccion.status_code, headers={"Location": redireccion.headers["location"]}
            )

    router = APIRouter(prefix="/demostracion", dependencies=[Depends(exigir_sesion)])
    plantillas = Jinja2Templates(directory=Path(__file__).parent / "plantillas")

    def pantalla(request: Request, aviso: str = "", estado: int = 200) -> Response:
        return plantillas.TemplateResponse(
            request=request,
            name="reloj_demostracion.html",
            context={"hora": ahora(), "aviso": aviso},
            status_code=estado,
        )

    @router.get("/reloj", name="reloj_demostracion", response_class=HTMLResponse)
    def consultar(request: Request) -> Response:
        return pantalla(request)

    @router.post("/reloj", response_class=HTMLResponse)
    def adelantar(request: Request, momento: datetime = Form()) -> Response:
        try:
            adelantar_hasta(momento)
        except ValueError:
            return pantalla(request, "El reloj solo se puede adelantar.", estado=400)
        return RedirectResponse(request.url_for("reloj_demostracion"), status_code=303)

    return router
