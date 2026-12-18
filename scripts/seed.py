"""Rellena los catálogos fijos: etapas, atributos y tipos (requisito 9).

Solo inserta los valores que falten, así que se puede ejecutar varias veces.
Ejecútalo desde la raíz del proyecto, después de crear las tablas:

    python -m scripts.crear_tablas
    python -m scripts.seed
"""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Atributo, Etapa, Tipo

# Las etapas se insertan en este orden, que es el que muestra el desplegable.
ETAPAS = ["Bebé", "Novato", "Campeón", "Ultimate", "Mega"]
ATRIBUTOS = ["Vacuna", "Datos", "Virus"]
TIPOS = ["Dragón", "Bestia", "Máquina", "Pez", "Planta/Insecto", "Sagrado", "Oscuro"]


def insertar_si_faltan(session, modelo, nombres: list[str]) -> int:
    """Inserta los nombres que no existan todavía en la tabla del modelo.

    Devuelve cuántos registros se han insertado.
    """
    existentes = set(session.scalars(select(modelo.nombre)))
    nuevos = [modelo(nombre=nombre) for nombre in nombres if nombre not in existentes]
    session.add_all(nuevos)
    return len(nuevos)


def sembrar() -> None:
    """Inserta etapas, atributos y tipos en una sola transacción."""
    with SessionLocal() as session:
        etapas = insertar_si_faltan(session, Etapa, ETAPAS)
        atributos = insertar_si_faltan(session, Atributo, ATRIBUTOS)
        tipos = insertar_si_faltan(session, Tipo, TIPOS)
        session.commit()

    print(f"\nInsertados: {etapas} etapas, {atributos} atributos y {tipos} tipos.")


if __name__ == "__main__":
    sembrar()
