"""Pruebas de app/repositories/digimon_repository.py.

Cada prueba usa una base de datos SQLite nueva y vacía en una carpeta temporal,
así que nunca se toca digimon.db.

Ejecuta desde la raíz del proyecto, con el entorno virtual activado:

    python -m pytest -v
"""

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Atributo, Etapa, Tipo
from app.repositories import digimon_repository as repo


# --------------------------------------------------------------------------
# Preparación (fixtures)
# --------------------------------------------------------------------------

@pytest.fixture
def fabrica_sesiones(tmp_path, monkeypatch):
    """Crea una base de datos de prueba vacía y hace que el repositorio la use."""
    engine = create_engine(f"sqlite:///{tmp_path / 'prueba.db'}")

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, _registro):
        """Igual que en app/database.py: SQLite necesita este PRAGMA."""
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    fabrica = sessionmaker(bind=engine)

    # Durante la prueba, el repositorio usa esta fábrica en lugar de la de
    # app/database.py. Al terminar, monkeypatch deja la original.
    monkeypatch.setattr(repo, "SessionLocal", fabrica)
    yield fabrica
    engine.dispose()


@pytest.fixture
def catalogos(fabrica_sesiones):
    """Inserta etapas, atributos y tipos de prueba y devuelve sus id."""
    with fabrica_sesiones() as session:
        registros = {
            "novato": Etapa(nombre="Novato"),
            "campeon": Etapa(nombre="Campeón"),
            "vacuna": Atributo(nombre="Vacuna"),
            "datos": Atributo(nombre="Datos"),
            "reptil": Tipo(nombre="Reptil"),
            "bestia": Tipo(nombre="Bestia"),
        }
        session.add_all(registros.values())
        session.commit()
        return {clave: registro.id for clave, registro in registros.items()}


def crear_agumon(c):
    """Crea Agumon (Novato, Vacuna, Reptil) para las pruebas."""
    return repo.crear(
        "Agumon",
        etapa_id=c["novato"],
        atributo_id=c["vacuna"],
        tipo_id=c["reptil"],
        descripcion="Reptil naranja.",
    )


def crear_gabumon(c):
    """Crea Gabumon (Novato, Datos, Bestia) para las pruebas."""
    return repo.crear(
        "Gabumon", etapa_id=c["novato"], atributo_id=c["datos"], tipo_id=c["bestia"]
    )


# --------------------------------------------------------------------------
# Crear y obtener
# --------------------------------------------------------------------------

def test_crear_y_obtener_por_id(catalogos):
    creado = crear_agumon(catalogos)

    obtenido = repo.obtener_por_id(creado.id)

    assert obtenido == creado
    assert obtenido.nombre == "Agumon"
    assert obtenido.etapa == "Novato"
    assert obtenido.atributo == "Vacuna"
    assert obtenido.tipo == "Reptil"


def test_crear_con_etapa_inexistente_lanza_error(catalogos):
    with pytest.raises(ValueError, match="comprueba"):
        repo.crear(
            "Tsunomon", etapa_id=999, atributo_id=catalogos["datos"], tipo_id=catalogos["bestia"]
        )


def test_crear_nombre_repetido_lanza_error(catalogos):
    crear_agumon(catalogos)

    with pytest.raises(ValueError, match="Ya existe"):
        repo.crear(
            "AGUMON",
            etapa_id=catalogos["novato"],
            atributo_id=catalogos["vacuna"],
            tipo_id=catalogos["reptil"],
        )


def test_crear_nombre_vacio_lanza_error(catalogos):
    with pytest.raises(ValueError, match="obligatorio"):
        repo.crear(
            "   ",
            etapa_id=catalogos["novato"],
            atributo_id=catalogos["vacuna"],
            tipo_id=catalogos["reptil"],
        )


def test_crear_con_atributo_inexistente_lanza_error(catalogos):
    with pytest.raises(ValueError, match="comprueba"):
        repo.crear(
            "Gabumon", etapa_id=catalogos["novato"], atributo_id=999, tipo_id=catalogos["bestia"]
        )


# --------------------------------------------------------------------------
# Listar y buscar
# --------------------------------------------------------------------------

def test_listar_todos_ordenados_por_nombre(catalogos):
    crear_gabumon(catalogos)
    crear_agumon(catalogos)

    nombres = [digimon.nombre for digimon in repo.listar_todos()]

    assert nombres == ["Agumon", "Gabumon"]


def test_buscar_por_nombre_sin_distinguir_mayusculas(catalogos):
    crear_agumon(catalogos)
    crear_gabumon(catalogos)

    assert [d.nombre for d in repo.buscar_por_nombre("GU")] == ["Agumon"]
    assert len(repo.buscar_por_nombre("mon")) == 2
    assert repo.buscar_por_nombre("xyz") == []


# --------------------------------------------------------------------------
# Actualizar
# --------------------------------------------------------------------------

def test_actualizar(catalogos):
    agumon = crear_agumon(catalogos)

    actualizado = repo.actualizar(
        agumon.id,
        "Greymon",
        etapa_id=catalogos["campeon"],
        atributo_id=catalogos["vacuna"],
        tipo_id=catalogos["reptil"],
        descripcion="Dinosaurio.",
    )

    assert actualizado.nombre == "Greymon"
    assert actualizado.etapa == "Campeón"
    assert repo.obtener_por_id(agumon.id) == actualizado


def test_actualizar_manteniendo_su_nombre(catalogos):
    agumon = crear_agumon(catalogos)

    actualizado = repo.actualizar(
        agumon.id,
        "Agumon",
        etapa_id=catalogos["novato"],
        atributo_id=catalogos["vacuna"],
        tipo_id=catalogos["reptil"],
        descripcion="Descripción nueva.",
    )

    assert actualizado.descripcion == "Descripción nueva."


def test_actualizar_con_nombre_de_otro_lanza_error(catalogos):
    agumon = crear_agumon(catalogos)
    crear_gabumon(catalogos)

    with pytest.raises(ValueError, match="Ya existe"):
        repo.actualizar(
            agumon.id,
            "gabumon",
            etapa_id=catalogos["novato"],
            atributo_id=catalogos["vacuna"],
            tipo_id=catalogos["reptil"],
        )


# --------------------------------------------------------------------------
# Borrar e id inexistentes
# --------------------------------------------------------------------------

def test_borrar(catalogos):
    agumon = crear_agumon(catalogos)

    assert repo.borrar(agumon.id) is True
    assert repo.obtener_por_id(agumon.id) is None


def test_id_inexistente(catalogos):
    assert repo.obtener_por_id(999) is None
    assert repo.borrar(999) is False
    assert (
        repo.actualizar(
            999,
            "Nadie",
            etapa_id=catalogos["novato"],
            atributo_id=catalogos["vacuna"],
            tipo_id=catalogos["reptil"],
        )
        is None
    )



# --------------------------------------------------------------------------
# Búsqueda con filtros combinables
# --------------------------------------------------------------------------

@pytest.fixture
def tres_digimon(catalogos):
    """Agumon (Novato, Vacuna, Reptil), Gabumon (Novato, Datos, Bestia) y
    Greymon (Campeón, Vacuna, Reptil). Devuelve los id de los catálogos."""
    crear_agumon(catalogos)
    crear_gabumon(catalogos)
    repo.crear(
        "Greymon",
        etapa_id=catalogos["campeon"],
        atributo_id=catalogos["vacuna"],
        tipo_id=catalogos["reptil"],
    )
    return catalogos


def nombres(digimones):
    """Lista de nombres, para comparar resultados de forma sencilla."""
    return [digimon.nombre for digimon in digimones]


def test_buscar_sin_filtros_devuelve_lo_mismo_que_listar_todos(tres_digimon):
    assert repo.buscar() == repo.listar_todos()
    assert nombres(repo.buscar()) == ["Agumon", "Gabumon", "Greymon"]


def test_buscar_solo_por_texto(tres_digimon):
    assert nombres(repo.buscar(texto="GU")) == ["Agumon"]
    # Un texto con solo espacios cuenta como «sin filtro».
    assert nombres(repo.buscar(texto="   ")) == ["Agumon", "Gabumon", "Greymon"]


def test_buscar_solo_por_etapa(tres_digimon):
    c = tres_digimon
    assert nombres(repo.buscar(etapa_id=c["novato"])) == ["Agumon", "Gabumon"]


def test_buscar_texto_etapa_y_atributo_combinados(tres_digimon):
    c = tres_digimon
    resultado = repo.buscar(texto="mon", etapa_id=c["novato"], atributo_id=c["vacuna"])
    assert nombres(resultado) == ["Agumon"]


def test_buscar_atributo_y_tipo_combinados(tres_digimon):
    c = tres_digimon
    resultado = repo.buscar(atributo_id=c["vacuna"], tipo_id=c["reptil"])
    assert nombres(resultado) == ["Agumon", "Greymon"]


def test_buscar_sin_resultados(tres_digimon):
    c = tres_digimon
    assert repo.buscar(etapa_id=c["campeon"], atributo_id=c["datos"]) == []
