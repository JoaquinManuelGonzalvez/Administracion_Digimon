"""Favoritos del usuario conectado (requisito 12).

Cualquier usuario con la sesión iniciada puede marcar y desmarcar favoritos
y ver su lista. El usuario se toma SIEMPRE de la sesión, nunca de un
parámetro: así nadie puede tocar los favoritos de otra persona.
"""

from app.repositories import digimon_repository, favorito_repository
from app.schemas import DigimonDTO
from app.services import sesion


def alternar(digimon_id: int) -> bool:
    """Marca el Digimon como favorito si no lo era, o lo desmarca si lo era.

    Devuelve True si ahora es favorito y False si ya no lo es.

    Raises:
        PermisoDenegadoError: si no hay sesión iniciada.
        ValueError: si el Digimon ya no existe.
    """
    usuario = sesion.requerir_sesion()
    if digimon_id in favorito_repository.ids_favoritos(usuario.id):
        favorito_repository.desmarcar(usuario.id, digimon_id)
        return False
    favorito_repository.marcar(usuario.id, digimon_id)
    return True


def ids_mis_favoritos() -> set[int]:
    """Devuelve los id de los favoritos del usuario conectado."""
    usuario = sesion.requerir_sesion()
    return favorito_repository.ids_favoritos(usuario.id)


def mis_favoritos() -> list[DigimonDTO]:
    """Devuelve los Digimon favoritos del usuario conectado, ordenados por nombre."""
    usuario = sesion.requerir_sesion()
    return digimon_repository.buscar(favoritos_de=usuario.id)
