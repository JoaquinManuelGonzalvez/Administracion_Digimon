"""Pruebas de los repositorios: digimon_repository.py, usuario_repository.py y favorito_repository.py.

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
from app.repositories import favorito_repository as favoritos_repo
from app.repositories import usuario_repository as usuarios_repo


# --------------------------------------------------------------------------
# Preparación (fixtures)
# --------------------------------------------------------------------------

@pytest.fixture
def fabrica_sesiones(tmp_path, monkeypatch):
    """Crea una base de datos de prueba vacía y hace que los repositorios la usen."""
    engine = create_engine(f"sqlite:///{tmp_path / 'prueba.db'}")

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, _registro):
        """Igual que en app/database.py: SQLite necesita este PRAGMA."""
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    fabrica = sessionmaker(bind=engine)

    # Durante la prueba, los repositorios usan esta fábrica en lugar de la de
    # app/database.py. Al terminar, monkeypatch deja la original.
    monkeypatch.setattr(repo, "SessionLocal", fabrica)
    monkeypatch.setattr(usuarios_repo, "SessionLocal", fabrica)
    monkeypatch.setattr(favoritos_repo, "SessionLocal", fabrica)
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


# --------------------------------------------------------------------------
# Orden y paginación
# --------------------------------------------------------------------------

@pytest.fixture
def doce_digimon(catalogos):
    """Digi01...Digi12: los impares son Novato y los pares Campeón (muchos empates)."""
    for numero in range(1, 13):
        repo.crear(
            f"Digi{numero:02d}",
            etapa_id=catalogos["novato"] if numero % 2 else catalogos["campeon"],
            atributo_id=catalogos["vacuna"],
            tipo_id=catalogos["reptil"],
        )
    return catalogos


def test_primera_pagina_y_totales(doce_digimon):
    pagina = repo.buscar_pagina(pagina=1, tamano_pagina=5)

    assert nombres(pagina.digimones) == ["Digi01", "Digi02", "Digi03", "Digi04", "Digi05"]
    assert (pagina.total, pagina.pagina, pagina.total_paginas) == (12, 1, 3)
    assert (pagina.desde, pagina.hasta) == (1, 5)


def test_ultima_pagina_incompleta(doce_digimon):
    pagina = repo.buscar_pagina(pagina=3, tamano_pagina=5)

    assert nombres(pagina.digimones) == ["Digi11", "Digi12"]
    assert (pagina.desde, pagina.hasta) == (11, 12)


def test_pagina_inexistente_devuelve_la_ultima(doce_digimon):
    pagina = repo.buscar_pagina(pagina=99, tamano_pagina=5)

    assert pagina.pagina == 3
    assert nombres(pagina.digimones) == ["Digi11", "Digi12"]


def test_paginas_con_empates_no_repiten_ni_pierden(doce_digimon):
    # Ordenar por etapa deja 6 empates en cada etapa: el desempate por nombre
    # hace que, juntando todas las páginas, salga cada Digimon una sola vez.
    vistos = []
    for numero in (1, 2, 3):
        pagina = repo.buscar_pagina(orden="etapa", pagina=numero, tamano_pagina=5)
        vistos += nombres(pagina.digimones)

    assert len(vistos) == 12
    assert sorted(vistos) == [f"Digi{n:02d}" for n in range(1, 13)]
    # Primero los Novato (impares) y después los Campeón (pares), cada grupo por nombre.
    assert vistos[:6] == ["Digi01", "Digi03", "Digi05", "Digi07", "Digi09", "Digi11"]


def test_paginacion_respeta_los_filtros(doce_digimon):
    c = doce_digimon
    pagina = repo.buscar_pagina(etapa_id=c["campeon"], pagina=2, tamano_pagina=5)

    assert pagina.total == 6
    assert nombres(pagina.digimones) == ["Digi12"]


def test_orden_por_etapa_sigue_la_evolucion(tres_digimon):
    # Novato se insertó antes que Campeón, así que tiene un id menor.
    ascendente = repo.buscar_pagina(orden="etapa", ascendente=True)
    descendente = repo.buscar_pagina(orden="etapa", ascendente=False)

    assert nombres(ascendente.digimones) == ["Agumon", "Gabumon", "Greymon"]
    assert nombres(descendente.digimones) == ["Greymon", "Agumon", "Gabumon"]


def test_orden_por_atributo_alfabetico(tres_digimon):
    pagina = repo.buscar_pagina(orden="atributo")

    # Datos (Gabumon) antes que Vacuna (Agumon y Greymon, desempatados por nombre).
    assert nombres(pagina.digimones) == ["Gabumon", "Agumon", "Greymon"]


def test_orden_por_tipo_descendente_con_desempate(tres_digimon):
    pagina = repo.buscar_pagina(orden="tipo", ascendente=False)

    # Reptil (Agumon y Greymon, por nombre) antes que Bestia (Gabumon).
    assert nombres(pagina.digimones) == ["Agumon", "Greymon", "Gabumon"]


def test_pagina_sin_resultados(tres_digimon):
    c = tres_digimon
    pagina = repo.buscar_pagina(etapa_id=c["campeon"], atributo_id=c["datos"])

    assert pagina.digimones == []
    assert (pagina.total, pagina.pagina, pagina.total_paginas) == (0, 1, 1)
    assert (pagina.desde, pagina.hasta) == (0, 0)


def test_orden_desconocido_lanza_error(tres_digimon):
    with pytest.raises(ValueError, match="Orden desconocido"):
        repo.buscar_pagina(orden="color")


# --------------------------------------------------------------------------
# Usuarios
# --------------------------------------------------------------------------
# El repositorio no calcula hashes, así que aquí basta un texto cualquiera.
HASH_PRUEBA = "hash-de-prueba"


def test_crear_usuario_y_obtenerlo(fabrica_sesiones):
    creado = usuarios_repo.crear("  Tai  ", HASH_PRUEBA)

    assert creado.nombre_usuario == "Tai"
    assert creado.rol == "usuario"  # rol por defecto (requisito 2)
    assert creado.es_admin is False
    assert not hasattr(creado, "password_hash")  # el hash no llega a la interfaz
    assert usuarios_repo.obtener_por_id(creado.id) == creado
    assert usuarios_repo.obtener_por_nombre("TAI") == creado  # sin distinguir mayúsculas


def test_crear_usuario_repetido_lanza_error(fabrica_sesiones):
    usuarios_repo.crear("tai", HASH_PRUEBA)

    with pytest.raises(usuarios_repo.UsuarioRepetidoError, match="Ya existe"):
        usuarios_repo.crear("TAI", HASH_PRUEBA)


def test_crear_usuario_datos_no_validos(fabrica_sesiones):
    with pytest.raises(ValueError, match="obligatorio"):
        usuarios_repo.crear("   ", HASH_PRUEBA)
    with pytest.raises(ValueError, match="Rol no válido"):
        usuarios_repo.crear("Matt", HASH_PRUEBA, rol="jefe")
    with pytest.raises(ValueError, match="hash"):
        usuarios_repo.crear("Matt", "")


def test_listar_usuarios_ordenados(fabrica_sesiones):
    usuarios_repo.crear("Sora", HASH_PRUEBA)
    usuarios_repo.crear("Izzy", HASH_PRUEBA, rol="admin")

    usuarios = usuarios_repo.listar_todos()

    assert [u.nombre_usuario for u in usuarios] == ["Izzy", "Sora"]
    assert [u.es_admin for u in usuarios] == [True, False]


def test_cambiar_rol(fabrica_sesiones):
    sora = usuarios_repo.crear("Sora", HASH_PRUEBA)

    assert usuarios_repo.cambiar_rol(sora.id, "admin").es_admin is True
    assert usuarios_repo.obtener_por_id(sora.id).rol == "admin"
    assert usuarios_repo.cambiar_rol(999, "admin") is None
    with pytest.raises(ValueError, match="Rol no válido"):
        usuarios_repo.cambiar_rol(sora.id, "jefe")


def test_obtener_credenciales(fabrica_sesiones):
    usuarios_repo.crear("Mimi", HASH_PRUEBA)

    credenciales = usuarios_repo.obtener_credenciales("mimi")

    assert credenciales.usuario.nombre_usuario == "Mimi"
    assert credenciales.password_hash == HASH_PRUEBA
    assert usuarios_repo.obtener_credenciales("nadie") is None


# --------------------------------------------------------------------------
# Favoritos
# --------------------------------------------------------------------------

def test_marcar_y_desmarcar_favorito(tres_digimon):
    tai = usuarios_repo.crear("Tai", HASH_PRUEBA)
    agumon = repo.buscar(texto="Agumon")[0]

    assert favoritos_repo.marcar(tai.id, agumon.id) is True
    assert favoritos_repo.marcar(tai.id, agumon.id) is False  # ya lo era: no se duplica
    assert favoritos_repo.ids_favoritos(tai.id) == {agumon.id}

    assert favoritos_repo.desmarcar(tai.id, agumon.id) is True
    assert favoritos_repo.desmarcar(tai.id, agumon.id) is False
    assert favoritos_repo.ids_favoritos(tai.id) == set()


def test_buscar_solo_favoritos_y_con_filtros(tres_digimon):
    c = tres_digimon
    tai = usuarios_repo.crear("Tai", HASH_PRUEBA)
    sora = usuarios_repo.crear("Sora", HASH_PRUEBA)
    for nombre in ("Agumon", "Gabumon"):
        favoritos_repo.marcar(tai.id, repo.buscar(texto=nombre)[0].id)

    assert nombres(repo.buscar(favoritos_de=tai.id)) == ["Agumon", "Gabumon"]
    assert repo.buscar(favoritos_de=sora.id) == []  # cada usuario tiene los suyos
    combinados = repo.buscar(favoritos_de=tai.id, atributo_id=c["vacuna"])
    assert nombres(combinados) == ["Agumon"]
    assert repo.buscar_pagina(favoritos_de=tai.id).total == 2


def test_borrar_digimon_quita_sus_favoritos(tres_digimon):
    tai = usuarios_repo.crear("Tai", HASH_PRUEBA)
    agumon = repo.buscar(texto="Agumon")[0]
    favoritos_repo.marcar(tai.id, agumon.id)

    repo.borrar(agumon.id)

    assert favoritos_repo.ids_favoritos(tai.id) == set()


def test_marcar_digimon_inexistente_lanza_error(tres_digimon):
    tai = usuarios_repo.crear("Tai", HASH_PRUEBA)

    with pytest.raises(ValueError, match="ya no existe"):
        favoritos_repo.marcar(tai.id, 999)
