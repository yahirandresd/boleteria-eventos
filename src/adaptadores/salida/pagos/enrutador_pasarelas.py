from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor, wait

from sqlalchemy import Engine, column, insert, select, table
from sqlalchemy.exc import SQLAlchemyError

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.salida.pasarela_pago import PasarelaPago

# Si la pasarela no responde en este tiempo, el pago queda pendiente (escenario 11, S-17).
SEGUNDOS_ESPERA_PASARELA = 10

# Tabla propia de este adaptador en src/datos/esquema.sql: qué pasarela recibió cada referencia.
_pasarelas_por_referencia = table(
    "pasarelas_por_referencia",
    column("referencia"),
    column("pasarela"),
)


class EnrutadorPasarelas(PasarelaPago):
    """Cobra con la pasarela activa y reembolsa con la que recibió el cobro (ADR-006).

    Recibe las pasarelas ya creadas, cada una con su nombre, el nombre de la activa y el motor
    de PostgreSQL. La configuración las elige con PASARELAS y PASARELA_ACTIVA (ADR-007), así que
    cambiar de pasarela o agregar otra no modifica este archivo ni el núcleo (escenarios 12 y 13).

    Antes de cobrar guarda en PostgreSQL qué pasarela recibe cada referencia, con SQLAlchemy Core
    (ADR-004). Así reembolsa con ella aunque después se reinicie el sistema con otra pasarela
    activa. El núcleo no conoce esa tabla: no distingue qué pasarela cobra (ADR-006).

    Si la pasarela activa no responde en SEGUNDOS_ESPERA_PASARELA, devuelve el pago como pendiente
    en vez de seguir esperando (escenario 11). Lo que devuelva o lance después se descarta: el
    resultado real llega por la confirmación de CU-06 (DT-01).
    """

    def __init__(self, pasarelas: Mapping[str, PasarelaPago], activa: str, motor: Engine) -> None:
        if activa not in pasarelas:
            raise ValueError(f"La pasarela activa {activa!r} no está entre las pasarelas configuradas.")
        self._pasarelas = dict(pasarelas)
        self._activa = activa
        self._motor = motor

    def cobrar(self, pago: Pago) -> tuple[str, EstadoPago]:
        # Se guarda antes de cobrar, en su propia transacción corta: si la pasarela no responde,
        # pudo haber cobrado igual (S-17). Si no se puede guardar, no se cobra.
        try:
            with self._motor.begin() as conexion:
                conexion.execute(
                    insert(_pasarelas_por_referencia).values(
                        referencia=pago.referencia, pasarela=self._activa
                    )
                )
        except SQLAlchemyError as error:
            # Cada adaptador traduce su falla a un error del núcleo (ADR-010).
            raise ErrorPago(
                f"No se pudo registrar la pasarela del cobro con referencia {pago.referencia}."
            ) from error
        return self._cobrar_con_espera(pago)

    def _cobrar_con_espera(self, pago: Pago) -> tuple[str, EstadoPago]:
        # El cobro corre en un hilo aparte para poder dejar de esperarlo a los 10 s: Python no
        # permite interrumpir una llamada ya iniciada. Si la pasarela responde a tiempo, se devuelve
        # su respuesta y sus errores se propagan igual que antes.
        ejecutor = ThreadPoolExecutor(max_workers=1)
        try:
            cobro = ejecutor.submit(self._pasarelas[self._activa].cobrar, pago)
            terminados, _ = wait([cobro], timeout=SEGUNDOS_ESPERA_PASARELA)
            if cobro in terminados:
                return cobro.result()

            # La pasarela pudo haber cobrado (S-17). Se conserva la referencia sin reintentar.
            print(
                f"[Enrutador de pasarelas] La pasarela {self._activa!r} no respondió en "
                f"{SEGUNDOS_ESPERA_PASARELA} s al cobro con referencia {pago.referencia}: "
                "queda pendiente."
            )
            return pago.referencia, EstadoPago.PENDIENTE
        finally:
            # No espera al hilo: el comprador recibe la respuesta ya. Al apagar el sistema, Python
            # sí espera a que terminen los cobros que sigan en curso.
            ejecutor.shutdown(wait=False)

    def reembolsar(self, referencia: str) -> None:
        try:
            with self._motor.connect() as conexion:
                nombre = conexion.execute(
                    select(_pasarelas_por_referencia.c.pasarela).where(
                        _pasarelas_por_referencia.c.referencia == referencia
                    )
                ).scalar_one_or_none()
        except SQLAlchemyError as error:
            raise ErrorPago(
                f"No se pudo consultar qué pasarela cobró la referencia {referencia}."
            ) from error
        if nombre is None:
            raise ErrorPago(f"No se sabe qué pasarela cobró la referencia {referencia}.")
        pasarela = self._pasarelas.get(nombre)
        if pasarela is None:
            raise ErrorPago(
                f"La pasarela {nombre!r} que cobró la referencia {referencia} ya no está configurada."
            )
        pasarela.reembolsar(referencia)
