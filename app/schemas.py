"""Objetos simples que los repositorios devuelven a la interfaz.

Son dataclasses de Python: no dependen de SQLAlchemy, así que las vistas
pueden usarlos sin importar nada de la base de datos.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogoDTO:
    """Una etapa, un atributo o un tipo: lo justo para rellenar un desplegable."""

    id: int
    nombre: str


@dataclass(frozen=True)
class DigimonDTO:
    """Datos de un Digimon listos para mostrar en pantalla.

    Incluye los id de los catálogos (para preseleccionar los desplegables al
    editar) y sus nombres (para mostrarlos en las tablas). frozen=True impide
    modificarlo por error: para cambiar un Digimon hay que usar el repositorio.
    """

    id: int
    nombre: str
    descripcion: str | None
    etapa_id: int
    etapa: str
    atributo_id: int
    atributo: str
    tipo_id: int
    tipo: str
