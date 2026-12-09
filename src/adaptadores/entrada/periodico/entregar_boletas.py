from hexagono.puertos.entrada.entregar_boletas import EntregarBoletas


class TareaEntregarBoletas:
    def __init__(self, entregar_boletas: EntregarBoletas) -> None:
        self._entregar_boletas = entregar_boletas

    def ejecutar(self) -> None:
        self._entregar_boletas.procesar_pendientes()
