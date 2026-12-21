"""Operaciones de administrador sobre los Digimon, con comprobación de permisos.

Las vistas llaman a estas funciones para ESCRIBIR (crear, editar, borrar y
cargar datos de ejemplo), nunca directamente al repositorio. Cada función
comprueba primero que el usuario conectado es administrador; si no, lanza
PermisoDenegadoError, aunque el botón no estuviera visible.

Para LEER (listar, buscar, paginar) las vistas siguen usando el repositorio,
porque todos los usuarios con sesión pueden hacerlo.
"""

from app.repositories import digimon_repository
from app.schemas import DigimonDTO
from app.services import datos_iniciales, sesion
from app.services.datos_iniciales import ResultadoCarga


def crear(
    nombre: str,
    *,
    etapa_id: int,
    atributo_id: int,
    tipo_id: int,
    descripcion: str | None = None,
) -> DigimonDTO:
    """Crea un Digimon (solo administradores). Mismos errores que digimon_repository.crear()."""
    sesion.requerir_admin()
    return digimon_repository.crear(
        nombre,
        etapa_id=etapa_id,
        atributo_id=atributo_id,
        tipo_id=tipo_id,
        descripcion=descripcion,
    )


def actualizar(
    digimon_id: int,
    nombre: str,
    *,
    etapa_id: int,
    atributo_id: int,
    tipo_id: int,
    descripcion: str | None = None,
) -> DigimonDTO | None:
    """Modifica un Digimon (solo administradores); None si no existe."""
    sesion.requerir_admin()
    return digimon_repository.actualizar(
        digimon_id,
        nombre,
        etapa_id=etapa_id,
        atributo_id=atributo_id,
        tipo_id=tipo_id,
        descripcion=descripcion,
    )


def borrar(digimon_id: int) -> bool:
    """Borra un Digimon (solo administradores); False si no existía."""
    sesion.requerir_admin()
    return digimon_repository.borrar(digimon_id)


def cargar_datos_ejemplo() -> ResultadoCarga:
    """Carga los catálogos y Digimon de ejemplo que falten (solo administradores)."""
    sesion.requerir_admin()
    return datos_iniciales.cargar_datos_iniciales()
