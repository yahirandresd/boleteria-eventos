import base64
import io

import qrcode

from hexagono.puertos.salida.generador_qr import GeneradorQr


class GeneradorQrImagen(GeneradorQr):
    """Genera el QR de una boleta con `qrcode` y `Pillow` (ADR-007).

    El QR contiene solo el código de la boleta, sin otros datos. La imagen sale en PNG y se
    devuelve en Base64 puro, sin el prefijo `data:image/png;base64,`.
    """

    def generar(self, codigo: str) -> str:
        # qrcode dibuja la imagen con Pillow; se guarda en memoria como PNG, sin tocar el disco.
        imagen = qrcode.make(codigo)
        buffer = io.BytesIO()
        imagen.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("ascii")
