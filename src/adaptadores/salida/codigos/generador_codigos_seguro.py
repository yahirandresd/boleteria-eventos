import secrets

from hexagono.puertos.salida.generador_codigos import GeneradorCodigos

# 128 bits aleatorios (EAC-06, ADR-007): 16 bytes.
BYTES_ALEATORIOS = 16


class GeneradorCodigosSeguro(GeneradorCodigos):
    """Genera códigos no adivinables con `secrets`: 32 caracteres hexadecimales en minúscula."""

    def generar(self) -> str:
        return secrets.token_hex(BYTES_ALEATORIOS)
