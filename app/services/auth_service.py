"""Seguridad de las contraseñas: generar y verificar hashes con Argon2id.

Usa PasswordHasher de argon2-cffi con sus parámetros por defecto. No se
inventa ningún cifrado propio: la biblioteca genera una sal aleatoria para
cada contraseña y la guarda dentro del propio hash, junto con el algoritmo y
sus parámetros.

En la fase siguiente aquí irán también el registro y el login.
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

LONGITUD_MINIMA_PASSWORD = 8

# Un único objeto para toda la aplicación: guarda la configuración (memoria,
# iteraciones, paralelismo) y no tiene estado entre llamadas.
_hasher = PasswordHasher()


def validar_password(password: str) -> None:
    """Comprueba que la contraseña cumple las reglas mínimas.

    Raises:
        ValueError: si tiene menos de LONGITUD_MINIMA_PASSWORD caracteres.
    """
    if len(password or "") < LONGITUD_MINIMA_PASSWORD:
        raise ValueError(
            f"La contraseña debe tener al menos {LONGITUD_MINIMA_PASSWORD} caracteres."
        )


def generar_hash(password: str) -> str:
    """Devuelve el hash Argon2id de la contraseña, listo para guardar en password_hash.

    Cada llamada usa una sal nueva, así que la misma contraseña da un hash
    distinto cada vez. El resultado ocupa alrededor de 100 caracteres.
    """
    return _hasher.hash(password)


def verificar_password(password: str, password_hash: str) -> bool:
    """Devuelve True si la contraseña corresponde al hash guardado.

    No descifra nada: vuelve a calcular el hash con la sal y los parámetros
    que hay dentro de password_hash y compara el resultado.
    Devuelve False si no coincide o si el hash guardado no es válido.
    """
    try:
        # Ojo al orden: argon2-cffi recibe primero el hash y después la contraseña.
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False
