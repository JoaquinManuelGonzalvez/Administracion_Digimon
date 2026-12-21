"""Objetos simples que los repositorios devuelven a la interfaz.

Son dataclasses de Python: no dependen de SQLAlchemy, así que las vistas
pueden usarlos sin importar nada de la base de datos.
"""

import math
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


@dataclass(frozen=True)
class PaginaDigimon:
    """Una página del listado de Digimon y los datos que necesita la vista para paginar."""

    digimones: list[DigimonDTO]  # solo los de esta página
    total: int                   # resultados en total con los filtros actuales
    pagina: int                  # página actual, empezando en 1
    tamano_pagina: int           # Digimon por página

    @property
    def total_paginas(self) -> int:
        """Número de páginas (al menos 1, aunque no haya resultados)."""
        return max(1, math.ceil(self.total / self.tamano_pagina))

    @property
    def desde(self) -> int:
        """Posición del primer Digimon de la página (0 si no hay ninguno)."""
        return (self.pagina - 1) * self.tamano_pagina + 1 if self.digimones else 0

    @property
    def hasta(self) -> int:
        """Posición del último Digimon de la página (0 si no hay ninguno)."""
        return (self.pagina - 1) * self.tamano_pagina + len(self.digimones)
