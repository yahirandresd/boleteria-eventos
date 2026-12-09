class ErrorIngreso(Exception):
    """Rechaza el ingreso sin revelar si falló el usuario o la contraseña."""

    def __init__(self) -> None:
        super().__init__("El usuario o la contraseña no son correctos")
