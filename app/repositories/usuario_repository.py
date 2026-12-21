"""Acceso a datos de los usuarios: crear, buscar, listar y cambiar el rol.

Sigue el mismo patrón que digimon_repository.py: una sesión por función,
commit() al modificar, rollback() si la base de datos rechaza el cambio, y
devuelve UsuarioDTO (app/schemas.py), que NO incluye el hash de la contraseña.

Este repositorio no calcula hashes: recibe el hash ya calculado por
app/services/auth_service.py.
"""

from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Usuario
from app.schemas import UsuarioDTO

LONGITUD_MAXIMA_NOMBRE = 50
ROLES = ("admin", "usuario")


class UsuarioRepetidoError(ValueError):
    """Ya existe un usuario con ese nombre (sin distinguir mayúsculas)."""


@dataclass(frozen=True)
class CredencialesUsuario:
    """Usuario y su hash, para comprobar la contraseña en el login.

    SOLO la usa app/services/auth_service.py. Por eso está definida aquí y no
    en schemas.py, que es lo que reciben las vistas: el hash nunca debe llegar
    a la interfaz.
    """

    usuario: UsuarioDTO
    password_hash: str


# --------------------------------------------------------------------------
# Lectura
# --------------------------------------------------------------------------

def obtener_por_id(usuario_id: int) -> UsuarioDTO | None:
    """Devuelve el usuario con ese id, o None si no existe."""
    with SessionLocal() as session:
        usuario = session.get(Usuario, usuario_id)
        return _a_dto(usuario) if usuario else None


def obtener_por_nombre(nombre_usuario: str) -> UsuarioDTO | None:
    """Devuelve el usuario con ese nombre (sin distinguir mayúsculas), o None."""
    with SessionLocal() as session:
        usuario = _buscar_por_nombre(session, nombre_usuario)
        return _a_dto(usuario) if usuario else None


def listar_todos() -> list[UsuarioDTO]:
    """Devuelve todos los usuarios ordenados por nombre."""
    with SessionLocal() as session:
        consulta = select(Usuario).order_by(Usuario.nombre_usuario)
        return [_a_dto(usuario) for usuario in session.scalars(consulta)]


def contar_admins() -> int:
    """Devuelve cuántos usuarios tienen rol de administrador."""
    with SessionLocal() as session:
        consulta = select(func.count()).select_from(Usuario).where(Usuario.rol == "admin")
        return session.scalar(consulta)


def obtener_credenciales(nombre_usuario: str) -> CredencialesUsuario | None:
    """Devuelve el usuario y su hash para el login, o None si no existe.

    Solo para app/services/auth_service.py: las vistas nunca deben llamarla.
    """
    with SessionLocal() as session:
        usuario = _buscar_por_nombre(session, nombre_usuario)
        if usuario is None:
            return None
        return CredencialesUsuario(usuario=_a_dto(usuario), password_hash=usuario.password_hash)


# --------------------------------------------------------------------------
# Escritura
# --------------------------------------------------------------------------

def crear(nombre_usuario: str, password_hash: str, rol: str = "usuario") -> UsuarioDTO:
    """Crea un usuario con el hash ya calculado y lo devuelve (sin el hash).

    Por defecto el rol es "usuario" (requisito 2: el registro nunca crea admins).

    Raises:
        UsuarioRepetidoError: si ya existe ese nombre (sin distinguir mayúsculas).
        ValueError: si el nombre está vacío o es demasiado largo, el rol no es
            válido o falta el hash.
    """
    nombre_usuario = _validar_nombre(nombre_usuario)
    _validar_rol(rol)
    if not password_hash:
        raise ValueError("Falta el hash de la contraseña.")

    with SessionLocal() as session:
        if _buscar_por_nombre(session, nombre_usuario) is not None:
            raise UsuarioRepetidoError(f"Ya existe el usuario «{nombre_usuario}».")
        usuario = Usuario(nombre_usuario=nombre_usuario, password_hash=password_hash, rol=rol)
        session.add(usuario)
        _confirmar(session)
        return _a_dto(usuario)


def cambiar_rol(usuario_id: int, rol: str) -> UsuarioDTO | None:
    """Cambia el rol de un usuario y lo devuelve; None si el id no existe.

    Raises:
        ValueError: si el rol no es "admin" ni "usuario".
    """
    _validar_rol(rol)
    with SessionLocal() as session:
        usuario = session.get(Usuario, usuario_id)
        if usuario is None:
            return None
        usuario.rol = rol
        _confirmar(session)
        return _a_dto(usuario)


# --------------------------------------------------------------------------
# Funciones internas
# --------------------------------------------------------------------------

def _buscar_por_nombre(session: Session, nombre_usuario: str) -> Usuario | None:
    """Busca un usuario por nombre sin distinguir mayúsculas."""
    consulta = select(Usuario).where(
        func.lower(Usuario.nombre_usuario) == (nombre_usuario or "").strip().lower()
    )
    return session.scalar(consulta)


def _validar_nombre(nombre_usuario: str) -> str:
    """Quita los espacios de los extremos y comprueba que el nombre es válido."""
    nombre_usuario = (nombre_usuario or "").strip()
    if not nombre_usuario:
        raise ValueError("El nombre de usuario es obligatorio.")
    if len(nombre_usuario) > LONGITUD_MAXIMA_NOMBRE:
        raise ValueError(
            f"El nombre de usuario no puede tener más de {LONGITUD_MAXIMA_NOMBRE} caracteres."
        )
    return nombre_usuario


def _validar_rol(rol: str) -> None:
    """Comprueba que el rol es uno de los permitidos."""
    if rol not in ROLES:
        raise ValueError(f"Rol no válido: {rol!r}. Usa 'admin' o 'usuario'.")


def _confirmar(session: Session) -> None:
    """Hace commit(); si la base de datos rechaza el cambio, hace rollback()."""
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise ValueError(
            "No se pudo guardar el usuario: el nombre ya existe o el rol no es válido."
        ) from error


def _a_dto(usuario: Usuario) -> UsuarioDTO:
    """Convierte el modelo en UsuarioDTO, sin el hash (con la sesión abierta)."""
    return UsuarioDTO(id=usuario.id, nombre_usuario=usuario.nombre_usuario, rol=usuario.rol)
