"""Usuario autenticado y comprobación de permisos por rol.

Guarda quién ha iniciado sesión mientras la aplicación está abierta. Es una
aplicación de escritorio con un solo usuario a la vez, así que basta una
variable del módulo: todas las vistas y servicios que importan este módulo
ven el mismo usuario.

Solo guarda un UsuarioDTO, que nunca contiene el hash de la contraseña.
"""

from app.schemas import UsuarioDTO

# Usuario con la sesión iniciada, o None si no hay nadie.
_usuario_actual: UsuarioDTO | None = None


class PermisoDenegadoError(PermissionError):
    """El usuario conectado no tiene permiso para hacer esta operación."""


def iniciar(usuario: UsuarioDTO) -> None:
    """Guarda el usuario que acaba de autenticarse."""
    global _usuario_actual
    _usuario_actual = usuario


def cerrar() -> None:
    """Cierra la sesión: ya no hay ningún usuario conectado."""
    global _usuario_actual
    _usuario_actual = None


def usuario_actual() -> UsuarioDTO | None:
    """Devuelve el usuario conectado, o None si no hay sesión."""
    return _usuario_actual


def hay_sesion() -> bool:
    """True si hay un usuario conectado."""
    return _usuario_actual is not None


def es_admin() -> bool:
    """True si el usuario conectado es administrador."""
    return _usuario_actual is not None and _usuario_actual.es_admin


def requerir_sesion() -> UsuarioDTO:
    """Devuelve el usuario conectado o lanza PermisoDenegadoError si no hay sesión."""
    if _usuario_actual is None:
        raise PermisoDenegadoError("Tienes que iniciar sesión.")
    return _usuario_actual


def requerir_admin() -> None:
    """Lanza PermisoDenegadoError si el usuario conectado no es administrador.

    Se llama al principio de cada operación de administrador, en los
    servicios, para que el permiso se compruebe aunque la interfaz falle.
    """
    if not es_admin():
        raise PermisoDenegadoError("Esta acción solo la puede hacer un administrador.")
