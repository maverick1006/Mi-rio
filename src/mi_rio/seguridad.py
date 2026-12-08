import hashlib
import hmac
import secrets

from .medidas import Error


def derivar(clave, sal):
    if not isinstance(clave, str) or not 12 <= len(clave.strip()) <= 128 or len(clave) > 128:
        raise Error("Usa una frase secreta de 12 a 128 caracteres.")
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, 600_000)


def credencial(clave):
    sal = secrets.token_bytes(16)
    return sal, derivar(clave, sal)


def verificar(clave, sal, huella):
    if not hmac.compare_digest(derivar(clave, sal), huella):
        raise Error("La frase secreta no coincide.")
