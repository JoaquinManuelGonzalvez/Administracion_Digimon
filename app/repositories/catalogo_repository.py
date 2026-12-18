"""Acceso a los catálogos: etapas, atributos y tipos.

Solo lectura: son listas fijas que se rellenan con scripts/seed.py. Devuelve
CatalogoDTO (app/schemas.py) para rellenar los desplegables de la interfaz.
"""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Atributo, Etapa, Tipo
from app.schemas import CatalogoDTO


def listar_etapas() -> list[CatalogoDTO]:
    """Devuelve las etapas en el orden en que se insertaron (Bebé, Novato, Campeón...)."""
    return _listar(Etapa, orden=Etapa.id)


def listar_atributos() -> list[CatalogoDTO]:
    """Devuelve los atributos ordenados alfabéticamente."""
    return _listar(Atributo, orden=Atributo.nombre)


def listar_tipos() -> list[CatalogoDTO]:
    """Devuelve los tipos ordenados alfabéticamente."""
    return _listar(Tipo, orden=Tipo.nombre)


def _listar(modelo, orden) -> list[CatalogoDTO]:
    """Lee todos los registros de un catálogo y los convierte en CatalogoDTO."""
    with SessionLocal() as session:
        consulta = select(modelo).order_by(orden)
        return [
            CatalogoDTO(id=registro.id, nombre=registro.nombre)
            for registro in session.scalars(consulta)
        ]
