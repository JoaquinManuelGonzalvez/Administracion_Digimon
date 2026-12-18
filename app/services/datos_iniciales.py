"""Datos iniciales: catálogos fijos y Digimon de ejemplo.

Lo usan dos sitios, con la misma función cargar_datos_iniciales():
- scripts/seed.py, desde la terminal.
- El botón «Cargar datos de ejemplo» de la pantalla de Digimon.

Es IDEMPOTENTE: se puede ejecutar tantas veces como se quiera. Solo inserta lo
que falta (comparando nombres sin distinguir mayúsculas); lo que ya existe no
se toca ni se duplica.

Todo se guarda en UNA sola transacción: o se insertan todos los registros que
faltan, o, si algo falla, no se guarda ninguno.
"""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Atributo, Digimon, Etapa, Tipo

# Catálogos fijos. Las etapas se insertan en este orden, que es el del desplegable.
ETAPAS = ["Bebé", "Novato", "Campeón", "Ultimate", "Mega"]
ATRIBUTOS = ["Vacuna", "Datos", "Virus"]
TIPOS = ["Dragón", "Bestia", "Máquina", "Pez", "Planta/Insecto", "Sagrado", "Oscuro"]

# (nombre, etapa, atributo, tipo, descripción). Solo usan valores de las listas de arriba.
DIGIMON_EJEMPLO = [
    ("Koromon", "Bebé", "Vacuna", "Bestia", "Cabeza rosada con largas orejas."),
    ("Agumon", "Novato", "Vacuna", "Dragón", "Pequeño dinosaurio que lanza llamas."),
    ("Gabumon", "Novato", "Datos", "Bestia", "Lleva puesta la piel de un Garurumon."),
    ("Patamon", "Novato", "Datos", "Sagrado", "Vuela batiendo sus grandes orejas."),
    ("Tentomon", "Novato", "Vacuna", "Planta/Insecto", "Insecto que lanza descargas eléctricas."),
    ("Gomamon", "Novato", "Vacuna", "Pez", "Mamífero marino muy juguetón."),
    ("Greymon", "Campeón", "Vacuna", "Dragón", "Dinosaurio gigante con casco."),
    ("Devimon", "Campeón", "Virus", "Oscuro", "Ángel caído de alas negras."),
    ("Andromon", "Ultimate", "Vacuna", "Máquina", "Androide de gran potencia."),
    ("WarGreymon", "Mega", "Vacuna", "Dragón", "Guerrero dragón con armadura."),
]


@dataclass(frozen=True)
class ResultadoCarga:
    """Cuántos registros de cada tipo se han insertado en una carga."""

    etapas: int
    atributos: int
    tipos: int
    digimones: int

    @property
    def total(self) -> int:
        """Número total de registros insertados."""
        return self.etapas + self.atributos + self.tipos + self.digimones

    def resumen(self) -> str:
        """Texto para mostrar al usuario (en el SnackBar o en la terminal)."""
        if self.total == 0:
            return "No faltaba nada: no se ha insertado ningún registro."
        return (
            f"Insertados {self.total} registros: {self.etapas} etapas, "
            f"{self.atributos} atributos, {self.tipos} tipos y {self.digimones} Digimon."
        )


def cargar_datos_iniciales() -> ResultadoCarga:
    """Inserta los catálogos fijos y los Digimon de ejemplo que falten.

    Raises:
        ValueError: si la base de datos rechaza algún registro. En ese caso se
            hace rollback() y no se guarda nada de esta carga.
    """
    with SessionLocal() as session:
        try:
            etapas = _insertar_catalogo(session, Etapa, ETAPAS)
            atributos = _insertar_catalogo(session, Atributo, ATRIBUTOS)
            tipos = _insertar_catalogo(session, Tipo, TIPOS)
            # flush() envía los INSERT pendientes sin confirmarlos (sin COMMIT),
            # para que los catálogos nuevos tengan id antes de crear los Digimon.
            session.flush()
            digimones = _insertar_digimones(session)
            session.commit()
        except IntegrityError as error:
            session.rollback()
            raise ValueError(
                "No se pudieron cargar los datos iniciales; no se ha guardado nada."
            ) from error

    return ResultadoCarga(etapas, atributos, tipos, digimones)


def _insertar_catalogo(session: Session, modelo, nombres: list[str]) -> int:
    """Añade a la sesión los nombres del catálogo que no existan. Devuelve cuántos."""
    existentes = {nombre.lower() for nombre in session.scalars(select(modelo.nombre))}
    nuevos = [modelo(nombre=nombre) for nombre in nombres if nombre.lower() not in existentes]
    session.add_all(nuevos)
    return len(nuevos)


def _insertar_digimones(session: Session) -> int:
    """Añade a la sesión los Digimon de ejemplo que no existan. Devuelve cuántos."""
    existentes = {nombre.lower() for nombre in session.scalars(select(Digimon.nombre))}
    id_etapa = _ids_por_nombre(session, Etapa)
    id_atributo = _ids_por_nombre(session, Atributo)
    id_tipo = _ids_por_nombre(session, Tipo)

    nuevos = [
        Digimon(
            nombre=nombre,
            descripcion=descripcion,
            etapa_id=id_etapa[etapa.lower()],
            atributo_id=id_atributo[atributo.lower()],
            tipo_id=id_tipo[tipo.lower()],
        )
        for nombre, etapa, atributo, tipo, descripcion in DIGIMON_EJEMPLO
        if nombre.lower() not in existentes
    ]
    session.add_all(nuevos)
    return len(nuevos)


def _ids_por_nombre(session: Session, modelo) -> dict[str, int]:
    """Devuelve {nombre en minúsculas: id} de todos los registros de un catálogo."""
    return {registro.nombre.lower(): registro.id for registro in session.scalars(select(modelo))}
