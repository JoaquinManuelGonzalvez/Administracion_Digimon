"""Acceso a los favoritos: marcar, desmarcar y saber cuáles tiene un usuario.

La relación N:M entre usuarios y digimones se guarda en la tabla favoritos.
Aquí se usa a través de la relationship Usuario.favoritos (secondary=tabla
favoritos): al añadir un Digimon a esa lista, SQLAlchemy inserta la fila en
favoritos, y al quitarlo, la borra.

Para LISTAR los favoritos con todos sus datos se usa
digimon_repository.buscar(favoritos_de=usuario_id), que reutiliza los
filtros, el orden y el joinedload.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Digimon, Usuario, tabla_favoritos


def marcar(usuario_id: int, digimon_id: int) -> bool:
    """Añade el Digimon a los favoritos del usuario.

    Devuelve True si se ha añadido y False si ya era favorito.

    Raises:
        ValueError: si el usuario o el Digimon no existen.
    """
    with SessionLocal() as session:
        usuario, digimon = _obtener(session, usuario_id, digimon_id)
        if digimon in usuario.favoritos:
            return False
        usuario.favoritos.append(digimon)  # INSERT INTO favoritos ...
        try:
            session.commit()
        except IntegrityError:
            # Otra ventana lo marcó a la vez: la clave primaria compuesta lo impide.
            session.rollback()
            return False
        return True


def desmarcar(usuario_id: int, digimon_id: int) -> bool:
    """Quita el Digimon de los favoritos del usuario.

    Devuelve True si se ha quitado y False si no era favorito.

    Raises:
        ValueError: si el usuario o el Digimon no existen.
    """
    with SessionLocal() as session:
        usuario, digimon = _obtener(session, usuario_id, digimon_id)
        if digimon not in usuario.favoritos:
            return False
        usuario.favoritos.remove(digimon)  # DELETE FROM favoritos WHERE ...
        session.commit()
        return True


def ids_favoritos(usuario_id: int) -> set[int]:
    """Devuelve los id de los Digimon favoritos del usuario.

    Lee solo la tabla favoritos, en una única consulta. La tabla de Digimon lo
    usa para pintar el corazón de cada fila sin una consulta por fila.
    """
    with SessionLocal() as session:
        consulta = select(tabla_favoritos.c.digimon_id).where(
            tabla_favoritos.c.usuario_id == usuario_id
        )
        return set(session.scalars(consulta))


def _obtener(session: Session, usuario_id: int, digimon_id: int) -> tuple[Usuario, Digimon]:
    """Carga el usuario y el Digimon, o lanza ValueError si alguno no existe."""
    usuario = session.get(Usuario, usuario_id)
    if usuario is None:
        raise ValueError("El usuario no existe.")
    digimon = session.get(Digimon, digimon_id)
    if digimon is None:
        raise ValueError("Ese Digimon ya no existe.")
    return usuario, digimon
