import re
from collections.abc import Callable

from hexagono.dominio.comprador import Comprador
from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.reserva import Reserva
from hexagono.dominio.tarifa import Tarifa
from hexagono.dominio.tipo_publico import TipoPublico
from hexagono.errores.error_consulta_sia import ErrorConsultaSia
from hexagono.errores.error_reserva import ErrorReserva
from hexagono.puertos.entrada.reservar_boletas import ReservarBoletas
from hexagono.puertos.entrada.resultado_reserva import ResultadoReserva
from hexagono.puertos.entrada.solicitud_reserva import SolicitudReserva
from hexagono.puertos.salida.consulta_sia import ConsultaSia
from hexagono.puertos.salida.generador_codigos import GeneradorCodigos
from hexagono.puertos.salida.reloj import Reloj
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


# Formato de los datos del comprador (escenario 19 de la spec de CU-04).
_DOCUMENTO = re.compile(r"[0-9]{5,12}")
_CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
_CELULAR = re.compile(r"3[0-9]{9}")


class ServicioReservarBoletas(ReservarBoletas):
    def __init__(
        self,
        crear_unidad_de_trabajo: Callable[[], UnidadDeTrabajo],
        consulta_sia: ConsultaSia,
        reloj: Reloj,
        generador_codigos: GeneradorCodigos,
    ) -> None:
        self._crear_unidad_de_trabajo = crear_unidad_de_trabajo
        self._consulta_sia = consulta_sia
        self._reloj = reloj
        self._generador_codigos = generador_codigos

    def ejecutar(self, solicitud: SolicitudReserva) -> ResultadoReserva:
        cantidad = solicitud.cantidad
        if not 1 <= cantidad <= 4:
            raise ErrorReserva("La cantidad debe estar entre 1 y 4 boletas.")

        documento = (solicitud.documento or "").strip()
        correo = (solicitud.correo or "").strip()
        celular = (solicitud.celular or "").strip()
        faltantes = [
            campo
            for campo, valor in (("documento", documento), ("correo", correo), ("celular", celular))
            if not valor
        ]
        if faltantes:
            raise ErrorReserva(f"Datos faltantes: {', '.join(faltantes)}.")

        formato_invalido = [
            f"{campo} ({regla})"
            for campo, valor, patron, regla in (
                ("documento", documento, _DOCUMENTO, "solo números, entre 5 y 12"),
                ("correo", correo, _CORREO, "como nombre@dominio.com"),
                ("celular", celular, _CELULAR, "10 dígitos que empiezan por 3"),
            )
            if not patron.fullmatch(valor)
        ]
        if formato_invalido:
            raise ErrorReserva(f"Formato no válido: {', '.join(formato_invalido)}.")

        try:
            tipo_publico = self._consulta_sia.clasificar(documento)
        except ErrorConsultaSia as error:
            raise ErrorReserva("No se pudo consultar el SIA. Intente de nuevo.") from error

        with self._crear_unidad_de_trabajo() as unidad:
            evento = unidad.eventos.obtener_con_bloqueo(solicitud.identificador_evento)
            ahora = self._reloj.ahora()
            if evento is None or not evento.esta_a_la_venta(ahora):
                raise ErrorReserva("El evento no está a la venta.")

            localidad = next(
                (item for item in evento.localidades if item.nombre == solicitud.nombre_localidad),
                None,
            )
            if localidad is None:
                raise ErrorReserva("La localidad no pertenece al evento.")

            activas = [
                reserva
                for reserva in unidad.reservas.listar_por_evento(evento.identificador)
                if reserva.estado == EstadoReserva.PAGADA or reserva.esta_vigente(ahora)
            ]
            if cantidad > localidad.cupo_disponible(activas, ahora):
                raise ErrorReserva("No hay cupo suficiente en la localidad.")

            del_comprador = [
                reserva for reserva in activas if reserva.comprador.documento == documento
            ]
            if sum(reserva.cantidad for reserva in del_comprador) + cantidad > 4:
                raise ErrorReserva("El documento supera el límite de 4 boletas en el evento.")

            precio_primera = localidad.precio
            aplica_descuento = tipo_publico != TipoPublico.GENERAL and not any(
                reserva.descuento_aplicado for reserva in del_comprador
            )
            if aplica_descuento:
                precio_primera = Tarifa.calcular_precio(localidad.precio, tipo_publico)

            reserva = Reserva.crear(
                identificador=self._generador_codigos.generar(),
                evento=evento,
                localidad=localidad,
                comprador=Comprador(documento, correo, celular),
                cantidad=cantidad,
                ahora=ahora,
                valor=precio_primera + localidad.precio * (cantidad - 1),
                descuento_aplicado=aplica_descuento,
            )
            unidad.reservas.agregar(reserva)
            unidad.confirmar()

        return ResultadoReserva(
            identificador_reserva=reserva.identificador,
            cantidad=reserva.cantidad,
            estado=reserva.estado.value,
            valor=reserva.valor,
            vencimiento=reserva.vencimiento.isoformat(),
            correo=reserva.comprador.correo,
            celular=reserva.comprador.celular,
        )
