from hexagono.puertos.entrada.enviar_avisos import EnviarAvisos


class TareaEnviarAvisos:
    def __init__(self, enviar_avisos: EnviarAvisos) -> None:
        self._enviar_avisos = enviar_avisos

    def ejecutar(self) -> None:
        self._enviar_avisos.procesar_pendientes()
