from typing import Annotated, Literal

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, StringConstraints

from hexagono.puertos.entrada.procesar_resultado_pago import ProcesarResultadoPago
from hexagono.puertos.entrada.solicitud_procesar_resultado_pago import SolicitudProcesarResultadoPago


class ConfirmacionPago(BaseModel):
    referencia: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    resultado: Literal["aprobado", "rechazado"]


def crear_router_confirmaciones_pago(procesar_resultado: ProcesarResultadoPago) -> APIRouter:
    router = APIRouter(prefix="/confirmaciones-pago")

    @router.post("", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
    def confirmar(confirmacion: ConfirmacionPago) -> Response:
        procesar_resultado.ejecutar(
            SolicitudProcesarResultadoPago(
                referencia=confirmacion.referencia,
                resultado=confirmacion.resultado,
            )
        )
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return router
