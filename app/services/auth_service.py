"""Autenticación: hash de contraseñas, login y registro.

Usa PasswordHasher de argon2-cffi (Argon2id) con sus parámetros por defecto.
No se inventa ningún cifrado propio: la biblioteca genera una sal aleatoria
para cada contraseña y la guarda dentro del propio hash, junto con el
algoritmo y sus parámetros.

Es el único sitio que usa usuario_repository.obtener_credenciales(): el hash
se compara aquí y nunca llega a la interfaz.
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.repositories import usuario_repository
from app.schemas import UsuarioDTO
from app.services import sesion

LONGITUD_MINIMA_PASSWORD = 8

# Mensajes exactos del login (requisito 5).
MENSAJE_LOGIN_INCORRECTO = "Usuario o contraseña incorrectos."
MENSAJE_CAMPOS_VACIOS = "Introduce el usuario y la contraseña."


class LoginError(ValueError):
    """No se ha podido iniciar sesión. El mensaje se puede mostrar tal cual."""


class DatosRegistroError(ValueError):
    """Un dato del registro no es válido. campo indica cuál: "nombre", "password" o "repetida"."""

    def __init__(self, campo: str, mensaje: str):
        super().__init__(mensaje)
        self.campo = campo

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


# Hash de una contraseña que nadie usa. Cuando el usuario no existe, se verifica
# contra él para que el login tarde lo mismo que con un usuario real.
_HASH_FALSO = _hasher.hash("contraseña-de-relleno-que-nunca-coincide")


def iniciar_sesion(nombre_usuario: str, password: str) -> UsuarioDTO:
    """Comprueba usuario y contraseña; si son correctos, inicia la sesión.

    Devuelve el usuario conectado (sin hash).

    Raises:
        LoginError: con MENSAJE_CAMPOS_VACIOS si falta algún dato, o con
            MENSAJE_LOGIN_INCORRECTO tanto si el usuario no existe como si la
            contraseña no coincide (el mismo texto en los dos casos).
    """
    if not (nombre_usuario or "").strip() or not password:
        raise LoginError(MENSAJE_CAMPOS_VACIOS)

    credenciales = usuario_repository.obtener_credenciales(nombre_usuario)
    if credenciales is None:
        verificar_password(password, _HASH_FALSO)  # mismo tiempo que con un usuario real
        raise LoginError(MENSAJE_LOGIN_INCORRECTO)
    if not verificar_password(password, credenciales.password_hash):
        raise LoginError(MENSAJE_LOGIN_INCORRECTO)

    sesion.iniciar(credenciales.usuario)
    return credenciales.usuario


def cerrar_sesion() -> None:
    """Cierra la sesión del usuario conectado."""
    sesion.cerrar()


def registrar(nombre_usuario: str, password: str, password_repetida: str) -> UsuarioDTO:
    """Crea una cuenta con rol "usuario" (requisito 2) y deja la sesión iniciada.

    Raises:
        DatosRegistroError: con campo="nombre" si el nombre falta, es muy largo
            o ya existe; "password" si la contraseña es demasiado corta;
            "repetida" si las dos contraseñas no coinciden.
    """
    nombre_usuario = (nombre_usuario or "").strip()
    if not nombre_usuario:
        raise DatosRegistroError("nombre", "El nombre de usuario es obligatorio.")
    try:
        validar_password(password)
    except ValueError as error:
        raise DatosRegistroError("password", str(error)) from error
    if password != password_repetida:
        raise DatosRegistroError("repetida", "Las contraseñas no coinciden.")

    try:
        # El rol no se recibe como parámetro: el registro nunca crea administradores.
        usuario = usuario_repository.crear(nombre_usuario, generar_hash(password), rol="usuario")
    except ValueError as error:
        raise DatosRegistroError("nombre", str(error)) from error

    sesion.iniciar(usuario)
    return usuario
