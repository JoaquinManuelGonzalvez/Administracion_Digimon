"""Gestión de usuarios para la pantalla Usuarios (solo administradores).

Cada función comprueba primero que el usuario conectado es administrador.
Aquí están también las reglas que protegen la administración:
- No se puede quitar el rol al último administrador.
- Un administrador no puede cambiar su propio rol (se lo pide a otro).
"""

from app.repositories import usuario_repository
from app.schemas import UsuarioDTO
from app.services import sesion


def listar_usuarios() -> list[UsuarioDTO]:
    """Devuelve todos los usuarios ordenados por nombre (solo administradores)."""
    sesion.requerir_admin()
    return usuario_repository.listar_todos()


def cambiar_rol(usuario_id: int, rol: str) -> UsuarioDTO | None:
    """Cambia el rol de un usuario (solo administradores); None si no existe.

    Raises:
        PermisoDenegadoError: si el usuario conectado no es administrador.
        ValueError: si el rol no es válido, si se quitaría el rol al último
            administrador o si el administrador intenta cambiar su propio rol.
    """
    sesion.requerir_admin()

    usuario = usuario_repository.obtener_por_id(usuario_id)
    if usuario is None:
        return None
    if usuario.rol == rol:
        return usuario  # no hay nada que cambiar

    if usuario.es_admin and usuario_repository.contar_admins() <= 1:
        raise ValueError("No se puede quitar el rol al último administrador.")
    if usuario.id == sesion.usuario_actual().id:
        raise ValueError("No puedes cambiar tu propio rol: pídeselo a otro administrador.")

    return usuario_repository.cambiar_rol(usuario_id, rol)
