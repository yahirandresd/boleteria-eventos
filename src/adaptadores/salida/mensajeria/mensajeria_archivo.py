import json
from os import getenv
from pathlib import Path

from hexagono.errores.error_mensajeria import ErrorMensajeria
from hexagono.puertos.salida.mensaje import Mensaje
from hexagono.puertos.salida.servicio_mensajeria import ServicioMensajeria

# Archivo de la carpeta de trabajo; `.gitignore` lo excluye.
ARCHIVO_MENSAJES = Path("mensajes.jsonl")

# Variable que simula la falla del servicio en la demostración (escenarios 7–9).
VARIABLE_FALLA = "MENSAJERIA_FALLA"


class MensajeriaArchivo(ServicioMensajeria):
    """Agrega cada mensaje como una línea JSON a `mensajes.jsonl`, con las imágenes en Base64.

    Si `MENSAJERIA_FALLA` vale `si`, lanza `ErrorMensajeria` sin escribir. La variable se lee
    en cada envío, así que se puede activar o desactivar sin reiniciar la aplicación.
    """

    def enviar(self, mensaje: Mensaje) -> None:
        """Escribe el mensaje en una sola línea al final del archivo o lanza `ErrorMensajeria`."""
        if getenv(VARIABLE_FALLA, "").strip().lower() == "si":
            raise ErrorMensajeria("Falla simulada del servicio de mensajería.")

        linea = json.dumps(
            {
                "destinatario": mensaje.destinatario,
                "asunto": mensaje.asunto,
                "texto": mensaje.texto,
                "imagenes": [
                    {"nombre": nombre, "png_base64": png_base64}
                    for nombre, png_base64 in mensaje.imagenes_adjuntas
                ],
            },
            ensure_ascii=False,
        )
        try:
            with ARCHIVO_MENSAJES.open("a", encoding="utf-8", newline="\n") as archivo:
                archivo.write(linea + "\n")
        except OSError as error:
            raise ErrorMensajeria("No se pudo escribir en el archivo de mensajes.") from error
