import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import AbstractContextManager, asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from adaptadores.entrada.periodico.entregar_boletas import TareaEntregarBoletas
from adaptadores.entrada.periodico.enviar_avisos import TareaEnviarAvisos
from adaptadores.entrada.periodico.reintentar_reembolsos import TareaReintentarReembolsos
from adaptadores.entrada.periodico.vencer_reservas import TareaVencerReservas
from adaptadores.entrada.web.cancelacion_evento import crear_router_cancelacion_evento
from adaptadores.entrada.web.cartelera import crear_router_cartelera
from adaptadores.entrada.web.confirmaciones_pago import crear_router_confirmaciones_pago
from adaptadores.entrada.web.consulta_reserva import crear_router_consulta_reserva
from adaptadores.entrada.web.demostracion import crear_router_demostracion
from adaptadores.entrada.web.edicion_evento import crear_router_edicion_evento
from adaptadores.entrada.web.ingreso import crear_router_ingreso
from adaptadores.entrada.web.pago import crear_router_pago
from adaptadores.entrada.web.publicacion_evento import crear_router_publicacion_evento
from adaptadores.entrada.web.registro_evento import crear_router_registro_evento
from adaptadores.entrada.web.reserva import crear_router_reserva
from adaptadores.entrada.web.sesion_organizador import SesionOrganizador
from adaptadores.salida.persistencia.bloqueo_reembolso_postgresql import BloqueoReembolsoPostgresql
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from configuracion.adaptadores import (
    cargar_adaptadores,
    cargar_clave_sesion,
    cargar_pasarela_pago,
    cargar_verificador_clave,
    crear_repositorio_organizadores,
)
from hexagono.aplicacion.servicio_cancelar_evento import ServicioCancelarEvento
from hexagono.aplicacion.servicio_consultar_borradores import ServicioConsultarBorradores
from hexagono.aplicacion.servicio_consultar_cartelera import ServicioConsultarCartelera
from hexagono.aplicacion.servicio_consultar_reserva import ServicioConsultarReserva
from hexagono.aplicacion.servicio_editar_evento import ServicioEditarEvento
from hexagono.aplicacion.servicio_entregar_boletas import ServicioEntregarBoletas
from hexagono.aplicacion.servicio_enviar_avisos import ServicioEnviarAvisos
from hexagono.aplicacion.servicio_ingresar_organizador import ServicioIngresarOrganizador
from hexagono.aplicacion.servicio_pagar_reserva import ServicioPagarReserva
from hexagono.aplicacion.servicio_procesar_resultado_pago import ServicioProcesarResultadoPago
from hexagono.aplicacion.servicio_publicar_evento import ServicioPublicarEvento
from hexagono.aplicacion.servicio_reembolsar_pago import ServicioReembolsarPago
from hexagono.aplicacion.servicio_registrar_evento import ServicioRegistrarEvento
from hexagono.aplicacion.servicio_reservar_boletas import ServicioReservarBoletas
from hexagono.aplicacion.servicio_vencer_reservas import ServicioVencerReservas
from hexagono.dominio.evento import Evento
from hexagono.dominio.organizador import Organizador
from hexagono.puertos.salida.repositorio_organizadores import RepositorioOrganizadores


INTERVALO_TAREAS_SEGUNDOS = 30
logger = logging.getLogger(__name__)


class _RepositorioOrganizadoresPorConsulta(RepositorioOrganizadores):
    def __init__(
        self, abrir_repositorio: Callable[[], AbstractContextManager[RepositorioOrganizadores]]
    ) -> None:
        self._abrir_repositorio = abrir_repositorio

    def buscar(self, usuario: str) -> Organizador | None:
        with self._abrir_repositorio() as repositorio:
            return repositorio.buscar(usuario)


async def _ejecutar_periodicamente(
    detener: asyncio.Event, *tareas: tuple[str, Callable[[], None]]
) -> None:
    while not detener.is_set():
        for nombre, ejecutar in tareas:
            if detener.is_set():
                return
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
    sesion = SesionOrganizador(clave_firma=cargar_clave_sesion(), reloj=adaptadores.reloj)
    pasarela = cargar_pasarela_pago(adaptadores.motor)
    reembolsar_pago = ServicioReembolsarPago(
        adaptadores.crear_unidad_de_trabajo,
        pasarela,
        BloqueoReembolsoPostgresql(adaptadores.motor),
    )
    enviar_avisos = ServicioEnviarAvisos(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        mensajeria=adaptadores.servicio_mensajeria,
    )
    entregar_boletas = ServicioEntregarBoletas(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        generador_codigos=adaptadores.generador_codigos,
        generador_qr=adaptadores.generador_qr,
        enviar_avisos=enviar_avisos,
    )
    procesar_resultado = ServicioProcesarResultadoPago(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        reembolsar=reembolsar_pago.ejecutar,
        enviar_avisos=enviar_avisos,
        entregar_boletas=entregar_boletas,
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
    tarea_emisiones = TareaEntregarBoletas(entregar_boletas)
    tarea_avisos = TareaEnviarAvisos(enviar_avisos)
    tarea_vencimiento = TareaVencerReservas(vencer_reservas)
    tarea_reembolsos = TareaReintentarReembolsos(
        adaptadores.crear_unidad_de_trabajo, reembolsar_pago
    )

    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI) -> AsyncIterator[None]:
        detener = asyncio.Event()
        procesos = [
            asyncio.create_task(
                _ejecutar_periodicamente(detener, ("vencimientos", tarea_vencimiento.ejecutar))
            ),
            asyncio.create_task(
                _ejecutar_periodicamente(detener, ("reembolsos", tarea_reembolsos.ejecutar))
            ),
            asyncio.create_task(
                _ejecutar_periodicamente(
                    detener,
                    ("emisiones", tarea_emisiones.ejecutar),
                    ("avisos", tarea_avisos.ejecutar),
                )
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
    consultar_reserva = ServicioConsultarReserva(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    aplicacion.include_router(crear_router_consulta_reserva(consultar_reserva))

    aplicacion.include_router(crear_router_pago(pagar_reserva))
    aplicacion.include_router(crear_router_confirmaciones_pago(procesar_resultado))

    ingresar_organizador = ServicioIngresarOrganizador(
        repositorio_organizadores=_RepositorioOrganizadoresPorConsulta(
            lambda: crear_repositorio_organizadores(adaptadores.motor)
        ),
        verificador_clave=cargar_verificador_clave(),
    )
    aplicacion.include_router(crear_router_ingreso(ingresar_organizador, sesion))

    registrar_evento = ServicioRegistrarEvento(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        generador_codigos=adaptadores.generador_codigos,
    )
    aplicacion.include_router(crear_router_registro_evento(registrar_evento, sesion))

    publicar_evento = ServicioPublicarEvento(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    consultar_borradores = ServicioConsultarBorradores(adaptadores.crear_unidad_de_trabajo)
    aplicacion.include_router(
        crear_router_publicacion_evento(publicar_evento, consultar_borradores, sesion)
    )

    editar_evento = ServicioEditarEvento(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
    )
    aplicacion.include_router(
        crear_router_edicion_evento(editar_evento, consultar_borradores, sesion)
    )

    cancelar_evento = ServicioCancelarEvento(
        crear_unidad_de_trabajo=adaptadores.crear_unidad_de_trabajo,
        reloj=adaptadores.reloj,
        reembolsar=reembolsar_pago.ejecutar,
        enviar_avisos=enviar_avisos,
    )

    def obtener_evento(identificador: str) -> Evento | None:
        with adaptadores.crear_unidad_de_trabajo() as unidad:
            return unidad.eventos.obtener(identificador)

    aplicacion.include_router(
        crear_router_cancelacion_evento(cancelar_evento, obtener_evento, sesion)
    )

    reloj = adaptadores.reloj
    if isinstance(reloj, RelojControlable):
        aplicacion.include_router(
            crear_router_demostracion(reloj.ahora, reloj.adelantar_hasta, sesion)
        )

    return aplicacion


app = crear_app()
