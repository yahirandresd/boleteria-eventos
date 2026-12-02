from enum import Enum


class TipoPublico(str, Enum):
    ESTUDIANTE = "estudiante"
    EGRESADO = "egresado"
    GENERAL = "general"
