from fastapi import FastAPI

from adaptadores.entrada.web.cartelera import crear_router_cartelera
from adaptadores.entrada.web.demostracion import crear_router_demostracion
from adaptadores.entrada.web.reserva import crear_router_reserva
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from configuracion.adaptadores import cargar_adaptadores
from hexagono.aplicacion.servicio_consultar_cartelera import ServicioConsultarCartelera
from hexagono.aplicacion.servicio_reservar_boletas import ServicioReservarBoletas


def crear_app() -> FastAPI:
    adaptadores = cargar_adaptadores()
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
    aplicacion = FastAPI()
    aplicacion.include_router(crear_router_cartelera(consultar_cartelera))
    aplicacion.include_router(crear_router_reserva(reservar_boletas))

    reloj = adaptadores.reloj
    if isinstance(reloj, RelojControlable):
        aplicacion.include_router(crear_router_demostracion(reloj.ahora, reloj.adelantar_hasta))

    return aplicacion


app = crear_app()
