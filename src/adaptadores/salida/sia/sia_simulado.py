import json
import time
from pathlib import Path
from typing import NoReturn

from hexagono.dominio.tipo_publico import TipoPublico
from hexagono.errores.error_consulta_sia import ErrorConsultaSia
from hexagono.puertos.salida.consulta_sia import ConsultaSia

# Clasificaciones ficticias del SIA (T-26), en la misma carpeta del adaptador.
DATOS_SIA = Path(__file__).with_name("datos_sia.json")

# Tiempo máximo de espera de la respuesta del SIA (S-02).
TIEMPO_MAXIMO = 5.0


class SiaSimulado(ConsultaSia):
    """SIA de demostración: lee las clasificaciones de un archivo JSON, sin conectarse al SIA real.

    Formato del archivo:
        {
            "clasificaciones": {"<documento>": ["estudiante", "egresado"]},
            "sin_respuesta": ["<documento>"]
        }

    El archivo debe ser un JSON bien formado con las dos claves y los documentos como texto.
    Si no existe, no cumple ese formato o tiene una clasificación desconocida, la consulta
    lanza ErrorConsultaSia.
    Un documento que no está en "clasificaciones" es público general.
    Un documento de "sin_respuesta" simula que el SIA no responde a tiempo.
    """

    def __init__(self, ruta_datos: str | Path = DATOS_SIA, tiempo_maximo: float = TIEMPO_MAXIMO) -> None:
        self._ruta_datos = Path(ruta_datos)
        self._tiempo_maximo = tiempo_maximo

    def clasificar(self, documento: str) -> TipoPublico:
        datos = self._leer_datos()
        if documento in datos["sin_respuesta"]:
            time.sleep(self._tiempo_maximo)
            self._fallar(f"El SIA no respondió en {self._tiempo_maximo:g} segundos para el documento {documento}.")
        tipo_publico = self._tipo_publico(self._condiciones(datos["clasificaciones"], documento))
        print(f"[SIA simulado] El documento {documento} es {tipo_publico.value}.")
        return tipo_publico

    def _leer_datos(self) -> dict:
        try:
            datos = json.loads(self._ruta_datos.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self._fallar(f"No se pudo leer {self._ruta_datos}: {error}")
        if not self._tiene_formato_esperado(datos):
            self._fallar(f"El archivo {self._ruta_datos} no tiene el formato esperado.")
        return datos

    @staticmethod
    def _tiene_formato_esperado(datos: object) -> bool:
        return (
            isinstance(datos, dict)
            and isinstance(datos.get("clasificaciones"), dict)
            and isinstance(datos.get("sin_respuesta"), list)
            and all(isinstance(documento, str) for documento in datos["sin_respuesta"])
        )

    def _condiciones(self, clasificaciones: dict, documento: str) -> set[TipoPublico]:
        valores = clasificaciones.get(documento, [])
        if not isinstance(valores, list):
            self._fallar(f"La clasificación del documento {documento} no es válida: {valores}.")
        try:
            return {TipoPublico(valor) for valor in valores}
        except ValueError:
            self._fallar(f"La clasificación del documento {documento} no es válida: {valores}.")

    @staticmethod
    def _tipo_publico(condiciones: set[TipoPublico]) -> TipoPublico:
        # Si es estudiante y egresado, se aplica el mayor descuento: el de estudiante (50 %).
        if TipoPublico.ESTUDIANTE in condiciones:
            return TipoPublico.ESTUDIANTE
        if TipoPublico.EGRESADO in condiciones:
            return TipoPublico.EGRESADO
        return TipoPublico.GENERAL

    @staticmethod
    def _fallar(detalle: str) -> NoReturn:
        print(f"[SIA simulado] Falla: {detalle}")
        raise ErrorConsultaSia(detalle)
