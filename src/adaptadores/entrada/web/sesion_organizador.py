import base64
import hashlib
import hmac
import json
from datetime import datetime, timedelta

from fastapi import Response
from fastapi.responses import RedirectResponse

from hexagono.puertos.salida.reloj import Reloj


class SesionOrganizador:
    """Crea y valida la cookie firmada de sesión del organizador."""

    NOMBRE_COOKIE = "sesion_organizador"
    DURACION = timedelta(hours=8)

    def __init__(self, clave_firma: str, reloj: Reloj) -> None:
        self._clave_firma = clave_firma.encode("utf-8")
        self._reloj = reloj

    def crear(self, respuesta: Response, usuario: str) -> None:
        """Adjunta una cookie firmada con el usuario y la hora del Reloj."""
        contenido = json.dumps(
            {"usuario": usuario, "ingreso": self._reloj.ahora().isoformat()},
            separators=(",", ":"),
        ).encode("utf-8")
        carga = base64.urlsafe_b64encode(contenido).decode("ascii").rstrip("=")
        firma = self._firmar(carga)
        respuesta.set_cookie(
            self.NOMBRE_COOKIE,
            f"{carga}.{firma}",
            max_age=int(self.DURACION.total_seconds()),
            httponly=True,
            samesite="lax",
        )

    def usuario_de(self, valor_cookie: str | None) -> str | None:
        """Devuelve el usuario solo si la firma y la vigencia son válidas."""
        if not valor_cookie:
            return None
        try:
            carga, firma = valor_cookie.rsplit(".", 1)
            if not hmac.compare_digest(firma, self._firmar(carga)):
                return None
            relleno = "=" * (-len(carga) % 4)
            datos = json.loads(base64.urlsafe_b64decode(carga + relleno))
            usuario = datos["usuario"]
            ingreso = datetime.fromisoformat(datos["ingreso"])
            if not isinstance(usuario, str) or not usuario or ingreso.tzinfo is None:
                return None
            transcurrido = self._reloj.ahora() - ingreso
            if transcurrido < timedelta(0) or transcurrido >= self.DURACION:
                return None
            return usuario
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            return None

    def redireccion_si_invalida(self, valor_cookie: str | None) -> RedirectResponse | None:
        """Devuelve el 303 al ingreso antes de ejecutar casos de uso si falla la sesión."""
        if self.usuario_de(valor_cookie) is None:
            return RedirectResponse(url="/ingreso", status_code=303)
        return None

    def borrar(self, respuesta: Response) -> None:
        """Elimina la cookie de sesión del navegador."""
        respuesta.delete_cookie(self.NOMBRE_COOKIE, httponly=True, samesite="lax")

    def _firmar(self, carga: str) -> str:
        digest = hmac.new(self._clave_firma, carga.encode("ascii"), hashlib.sha256).digest()
        return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
