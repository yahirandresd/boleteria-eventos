from hexagono.puertos.salida.mensaje import Mensaje
from hexagono.puertos.salida.servicio_mensajeria import ServicioMensajeria


class MensajeriaConsola(ServicioMensajeria):
    """Servicio de mensajería de demostración que imprime cada mensaje en la consola (ADR-007).

    Muestra el destinatario, el asunto y el texto, que ya trae los códigos de las boletas. De cada
    imagen adjunta solo deja constancia de su nombre y su tamaño, sin volcar el Base64. Nunca lanza
    ErrorMensajeria: imprimir en la consola no falla como un servicio externo.
    """

    def enviar(self, mensaje: Mensaje) -> None:
        print(f"[Mensajería consola] Para: {mensaje.destinatario}")
        print(f"[Mensajería consola] Asunto: {mensaje.asunto}")
        print(mensaje.texto)
        for nombre, contenido in mensaje.imagenes_adjuntas:
            print(f"[Mensajería consola] Imagen adjunta: {nombre} ({self._tamano_en_bytes(contenido)} bytes)")

    @staticmethod
    def _tamano_en_bytes(contenido: str) -> int:
        # Tamaño del PNG calculado sobre el Base64, sin decodificarlo: cada 4 caracteres son
        # 3 bytes, menos los caracteres de relleno "=" del final.
        return len(contenido) * 3 // 4 - contenido[-2:].count("=")
