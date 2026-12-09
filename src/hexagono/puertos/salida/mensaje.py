from dataclasses import dataclass


# Nombre de la imagen y PNG en Base64 puro.
ImagenAdjunta = tuple[str, str]


@dataclass
class Mensaje:
    destinatario: str
    asunto: str
    texto: str
    imagenes_adjuntas: tuple[ImagenAdjunta, ...] = ()
