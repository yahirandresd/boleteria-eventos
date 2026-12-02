from hexagono.dominio.tipo_publico import TipoPublico


class Tarifa:
    _PORCENTAJES = {
        TipoPublico.ESTUDIANTE: 50,
        TipoPublico.EGRESADO: 30,
        TipoPublico.GENERAL: 0,
    }

    @staticmethod
    def calcular_precio(precio: int, tipo_publico: TipoPublico) -> int:
        porcentaje = Tarifa._PORCENTAJES[tipo_publico]
        return (precio * (100 - porcentaje) + 50) // 100
