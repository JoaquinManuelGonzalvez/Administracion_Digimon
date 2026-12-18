"""Pruebas de app/services/datos_iniciales.py: la carga debe ser idempotente.

Cada prueba usa una base de datos SQLite nueva y vacía en una carpeta temporal,
así que nunca se toca digimon.db.

Ejecuta desde la raíz del proyecto:  python -m pytest -v
"""

import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Atributo, Digimon, Etapa, Tipo
from app.services import datos_iniciales


@pytest.fixture
def fabrica_sesiones(tmp_path, monkeypatch):
    """Crea una base de datos de prueba vacía y hace que el servicio la use."""
    engine = create_engine(f"sqlite:///{tmp_path / 'prueba.db'}")

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, _registro):
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    fabrica = sessionmaker(bind=engine)
    monkeypatch.setattr(datos_iniciales, "SessionLocal", fabrica)
    yield fabrica
    engine.dispose()


def contar(fabrica, modelo) -> int:
    """Cuenta las filas de la tabla de un modelo."""
    with fabrica() as session:
        return session.scalar(select(func.count()).select_from(modelo))


def test_primera_carga_inserta_todo(fabrica_sesiones):
    resultado = datos_iniciales.cargar_datos_iniciales()

    assert resultado.etapas == len(datos_iniciales.ETAPAS)
    assert resultado.atributos == len(datos_iniciales.ATRIBUTOS)
    assert resultado.tipos == len(datos_iniciales.TIPOS)
    assert resultado.digimones == len(datos_iniciales.DIGIMON_EJEMPLO)
    assert contar(fabrica_sesiones, Digimon) == len(datos_iniciales.DIGIMON_EJEMPLO)


def test_segunda_carga_no_inserta_nada(fabrica_sesiones):
    datos_iniciales.cargar_datos_iniciales()

    resultado = datos_iniciales.cargar_datos_iniciales()

    assert resultado.total == 0
    assert "No faltaba nada" in resultado.resumen()
    assert contar(fabrica_sesiones, Etapa) == len(datos_iniciales.ETAPAS)
    assert contar(fabrica_sesiones, Atributo) == len(datos_iniciales.ATRIBUTOS)
    assert contar(fabrica_sesiones, Tipo) == len(datos_iniciales.TIPOS)
    assert contar(fabrica_sesiones, Digimon) == len(datos_iniciales.DIGIMON_EJEMPLO)


def test_solo_completa_lo_que_falta(fabrica_sesiones):
    # Ya existen una etapa y un Digimon de los de ejemplo (con otras mayúsculas).
    with fabrica_sesiones() as session:
        novato = Etapa(nombre="novato")
        vacuna = Atributo(nombre="Vacuna")
        dragon = Tipo(nombre="Dragón")
        session.add(Digimon(nombre="AGUMON", etapa=novato, atributo=vacuna, tipo=dragon))
        session.commit()

    resultado = datos_iniciales.cargar_datos_iniciales()

    assert resultado.etapas == len(datos_iniciales.ETAPAS) - 1
    assert resultado.digimones == len(datos_iniciales.DIGIMON_EJEMPLO) - 1
    assert contar(fabrica_sesiones, Etapa) == len(datos_iniciales.ETAPAS)
    assert contar(fabrica_sesiones, Digimon) == len(datos_iniciales.DIGIMON_EJEMPLO)
