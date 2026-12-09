from dataclasses import dataclass


@dataclass
class ResultadoEntregaBoletas:
    cantidad_boletas_emitidas: int
    estado_emision: str
