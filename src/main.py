import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from adaptadores.entrada.periodico.vencer_reservas import TareaVencerReservas
from adaptadores.entrada.web.cartelera import crear_router_cartelera
from adaptadores.entrada.web.demostracion import crear_router_demostracion
from adaptadores.entrada.web.pago import crear_router_pago
from adaptadores.entrada.web.publicacion_evento import crear_router_publicacion_evento
from adaptadores.entrada.web.registro_evento import crear_router_registro_evento
from adaptadores.entrada.web.reserva import crear_router_reserva
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from configuracion.adaptadores import cargar_adaptadores, cargar_pasarela_pago
from hexagono.aplicacion.servicio_consultar_cartelera import ServicioConsultarCartelera
from hexagono.aplicacion.servicio_pagar_reserva import ServicioPagarReserva
from hexagono.aplicacion.servicio_procesar_resultado_pago import ServicioProcesarResultadoPago
from hexagono.aplicacion.servicio_publicar_evento import ServicioPublicarEvento
from hexagono.aplicacion.servicio_registrar_evento import ServicioRegistrarEvento
from hexagono.aplicacion.servicio_reservar_boletas import ServicioReservarBoletas
from hexagono.aplicacion.servicio_vencer_reservas import ServicioVencerReservas


INTERVALO_VENCIMIENTO_SEGUNDOS = 30
logger = logging.getLogger(__name__)


async def _procesar_vencimientos(tarea: TareaVencerReservas, detener: asyncio.Event) -> None:
    while not detener.is_set():
        try:
            await asyncio.to_thread(tarea.ejecutar)
        except Exception:
            logger.exception("No se pudieron procesar los vencimientos de reservas.")

        try:
            await asyncio.wait_for(detener.wait(), INTERVALO_VENCIMIENTO_SEGUNDOS)
        except TimeoutError:
            continue


def crear_app() -> FastAPI:
    adaptadores = cargar_adaptadores()
    procesar_resultado = ServicioProcesarResultadoPago(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    pagar_reserva = ServicioPagarReserva(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        generador_codigos=adaptadores.generador_codigos,
        pasarela=cargar_pasarela_pago(adaptadores.motor),
        procesar_resultado=procesar_resultado,
    )
    reservar_boletas = ServicioReservarBoletas(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        consulta_sia=adaptadores.consulta_sia,
        reloj=adaptadores.reloj,
        generador_codigos=adaptadores.generador_codigos,
    )
    consultar_cartelera = ServicioConsultarCartelera(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    vencer_reservas = ServicioVencerReservas(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    tarea_vencimiento = TareaVencerReservas(vencer_reservas)

    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
        detener = asyncio.Event()
        proceso = asyncio.create_task(_procesar_vencimientos(tarea_vencimiento, detener))
        try:
            yield
        finally:
            detener.set()
            await proceso

    aplicacion = FastAPI(lifespan=ciclo_de_vida)
    aplicacion.mount("/estaticos", StaticFiles(directory=Path(__file__).parent / "adaptadores" / "entrada" / "web" / "estaticos"), name="estaticos")
    aplicacion.include_router(crear_router_cartelera(consultar_cartelera))
    aplicacion.include_router(crear_router_reserva(reservar_boletas))

    aplicacion.include_router(crear_router_pago(pagar_reserva))

    registrar_evento = ServicioRegistrarEvento(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        generador_codigos=adaptadores.generador_codigos,
    )
    aplicacion.include_router(crear_router_registro_evento(registrar_evento))

    publicar_evento = ServicioPublicarEvento(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    aplicacion.include_router(crear_router_publicacion_evento(publicar_evento))

    reloj = adaptadores.reloj
    if isinstance(reloj, RelojControlable):
        aplicacion.include_router(crear_router_demostracion(reloj.ahora, reloj.adelantar_hasta))

    return aplicacion


app = crear_app()
