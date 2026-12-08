import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from adaptadores.entrada.periodico.reintentar_reembolsos import TareaReintentarReembolsos
from adaptadores.entrada.periodico.vencer_reservas import TareaVencerReservas
from adaptadores.entrada.web.cartelera import crear_router_cartelera
from adaptadores.entrada.web.confirmaciones_pago import crear_router_confirmaciones_pago
from adaptadores.entrada.web.demostracion import crear_router_demostracion
from adaptadores.entrada.web.pago import crear_router_pago
from adaptadores.entrada.web.publicacion_evento import crear_router_publicacion_evento
from adaptadores.entrada.web.registro_evento import crear_router_registro_evento
from adaptadores.entrada.web.reserva import crear_router_reserva
from adaptadores.salida.persistencia.bloqueo_reembolso_postgresql import BloqueoReembolsoPostgresql
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from configuracion.adaptadores import cargar_adaptadores, cargar_pasarela_pago
from hexagono.aplicacion.servicio_consultar_cartelera import ServicioConsultarCartelera
from hexagono.aplicacion.servicio_pagar_reserva import ServicioPagarReserva
from hexagono.aplicacion.servicio_procesar_resultado_pago import ServicioProcesarResultadoPago
from hexagono.aplicacion.servicio_publicar_evento import ServicioPublicarEvento
from hexagono.aplicacion.servicio_reembolsar_pago import ServicioReembolsarPago
from hexagono.aplicacion.servicio_registrar_evento import ServicioRegistrarEvento
from hexagono.aplicacion.servicio_reservar_boletas import ServicioReservarBoletas
from hexagono.aplicacion.servicio_vencer_reservas import ServicioVencerReservas


INTERVALO_TAREAS_SEGUNDOS = 30
logger = logging.getLogger(__name__)


async def _ejecutar_periodicamente(
    ejecutar: Callable[[], None], detener: asyncio.Event, nombre: str
) -> None:
    while not detener.is_set():
        try:
            await asyncio.to_thread(ejecutar)
        except Exception:
            logger.exception("Falló la tarea periódica de %s.", nombre)

        try:
            await asyncio.wait_for(detener.wait(), INTERVALO_TAREAS_SEGUNDOS)
        except TimeoutError:
            continue


def crear_app() -> FastAPI:
    adaptadores = cargar_adaptadores()
    pasarela = cargar_pasarela_pago(adaptadores.motor)
    reembolsar_pago = ServicioReembolsarPago(
        adaptadores.crear_unidad_de_trabajo,
        pasarela,
        BloqueoReembolsoPostgresql(adaptadores.motor),
    )
    procesar_resultado = ServicioProcesarResultadoPago(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        reembolsar=reembolsar_pago.ejecutar,
    )
    pagar_reserva = ServicioPagarReserva(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        generador_codigos=adaptadores.generador_codigos,
        pasarela=pasarela,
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
    tarea_reembolsos = TareaReintentarReembolsos(
        adaptadores.crear_unidad_de_trabajo, reembolsar_pago
    )

    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
        detener = asyncio.Event()
        procesos = [
            asyncio.create_task(
                _ejecutar_periodicamente(tarea_vencimiento.ejecutar, detener, "vencimientos")
            ),
            asyncio.create_task(
                _ejecutar_periodicamente(tarea_reembolsos.ejecutar, detener, "reembolsos")
            ),
        ]
        try:
            yield
        finally:
            detener.set()
            await asyncio.gather(*procesos)

    aplicacion = FastAPI(lifespan=ciclo_de_vida)
    aplicacion.mount("/estaticos", StaticFiles(directory=Path(__file__).parent / "adaptadores" / "entrada" / "web" / "estaticos"), name="estaticos")
    aplicacion.include_router(crear_router_cartelera(consultar_cartelera))
    aplicacion.include_router(crear_router_reserva(reservar_boletas))

    aplicacion.include_router(crear_router_pago(pagar_reserva))
    aplicacion.include_router(crear_router_confirmaciones_pago(procesar_resultado))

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
