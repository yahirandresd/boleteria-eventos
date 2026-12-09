import hashlib
import hmac
import re
import secrets

from hexagono.puertos.salida.verificador_clave import VerificadorClave

# Parámetros de scrypt (ADR-009). El plan no los fija: n=2**14, r=8, p=5 es una de las
# combinaciones mínimas equivalentes que da OWASP (Password Storage Cheat Sheet) para
# scrypt (n=2**17, r=8, p=1 equivale a n=2**14, r=8, p=5). Se eligió esta porque pide unos
# 16 MiB de memoria (128 * n * r bytes) y no supera el límite de memoria por defecto de
# hashlib.scrypt; n=2**17 pediría unos 128 MiB y hashlib.scrypt fallaría sin maxmem.
COSTO_N = 2**14
TAMANO_BLOQUE_R = 8
PARALELISMO_P = 5
BYTES_RESUMEN = 32
BYTES_SAL = 16

# El resumen y la sal se guardan como texto hexadecimal en minúscula (columnas TEXT).
_HEXADECIMAL = re.compile(r"[0-9a-f]+")


class VerificadorClaveScrypt(VerificadorClave):
    """Verifica contraseñas con `hashlib.scrypt` y sal por cuenta, en tiempo constante."""

    def coincide(self, contrasena: str, resumen: str, sal: str) -> bool:
        resumen_bytes = _decodificar(resumen, BYTES_RESUMEN)
        sal_bytes = _decodificar(sal, BYTES_SAL)
        if not isinstance(contrasena, str) or resumen_bytes is None or sal_bytes is None:
            return False
        calculado = _derivar(contrasena, sal_bytes)
        return hmac.compare_digest(calculado, resumen_bytes)

    def calcular(self, contrasena: str) -> tuple[str, str]:
        """Devuelve `(resumen, sal)` en hexadecimal para una contraseña, con una sal nueva."""
        sal_bytes = secrets.token_bytes(BYTES_SAL)
        return _derivar(contrasena, sal_bytes).hex(), sal_bytes.hex()


def _derivar(contrasena: str, sal: bytes) -> bytes:
    return hashlib.scrypt(
        contrasena.encode("utf-8"),
        salt=sal,
        n=COSTO_N,
        r=TAMANO_BLOQUE_R,
        p=PARALELISMO_P,
        dklen=BYTES_RESUMEN,
    )


def _decodificar(texto: str, longitud: int) -> bytes | None:
    """Convierte el texto hexadecimal a bytes; si está mal formado, devuelve None."""
    if not isinstance(texto, str) or len(texto) != 2 * longitud:
        return None
    if _HEXADECIMAL.fullmatch(texto) is None:
        return None
    return bytes.fromhex(texto)
