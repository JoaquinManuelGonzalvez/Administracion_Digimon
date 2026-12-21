"""Pruebas de autenticación y permisos.

- Hash y verificación de contraseñas (sin base de datos).
- Login, registro y permisos por rol (con una base de datos SQLite temporal,
  así que nunca se toca digimon.db).

Ejecuta desde la raíz del proyecto:  python -m pytest -v
"""

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Atributo, Etapa, Tipo
from app.repositories import digimon_repository, favorito_repository, usuario_repository
from app.services import auth_service, digimon_service, favorito_service, sesion, usuario_service


def test_el_hash_es_argon2id_y_cabe_en_la_columna():
    password_hash = auth_service.generar_hash("agumon2026")

    assert password_hash.startswith("$argon2id$")
    assert len(password_hash) <= 255
    assert "agumon2026" not in password_hash  # la contraseña no aparece en el hash


def test_la_misma_contrasena_da_hashes_distintos():
    # Cada hash lleva su propia sal aleatoria.
    assert auth_service.generar_hash("agumon2026") != auth_service.generar_hash("agumon2026")


def test_verificar_contrasena_correcta_e_incorrecta():
    password_hash = auth_service.generar_hash("agumon2026")

    assert auth_service.verificar_password("agumon2026", password_hash) is True
    assert auth_service.verificar_password("Agumon2026", password_hash) is False
    assert auth_service.verificar_password("", password_hash) is False


def test_verificar_con_hash_no_valido_devuelve_false():
    assert auth_service.verificar_password("agumon2026", "esto-no-es-un-hash") is False


def test_validar_password():
    auth_service.validar_password("12345678")  # 8 caracteres: válida, no lanza nada

    with pytest.raises(ValueError, match="al menos 8"):
        auth_service.validar_password("1234567")


# --------------------------------------------------------------------------
# Preparación: base de datos temporal y sesión cerrada en cada prueba
# --------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def sin_sesion():
    """Cada prueba empieza y termina sin nadie conectado."""
    sesion.cerrar()
    yield
    sesion.cerrar()


@pytest.fixture
def bd(tmp_path, monkeypatch):
    """Base de datos de prueba vacía; los repositorios la usan durante la prueba."""
    engine = create_engine(f"sqlite:///{tmp_path / 'prueba.db'}")

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, _registro):
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    fabrica = sessionmaker(bind=engine)
    monkeypatch.setattr(usuario_repository, "SessionLocal", fabrica)
    monkeypatch.setattr(digimon_repository, "SessionLocal", fabrica)
    monkeypatch.setattr(favorito_repository, "SessionLocal", fabrica)
    yield fabrica
    engine.dispose()


def crear_usuario(nombre, password="contraseña1", rol="usuario"):
    """Crea un usuario con su hash real, como lo haría la aplicación."""
    return usuario_repository.crear(nombre, auth_service.generar_hash(password), rol=rol)


@pytest.fixture
def catalogo_ids(bd):
    """Una etapa, un atributo y un tipo, para poder crear Digimon."""
    with bd() as session:
        etapa, atributo, tipo = Etapa(nombre="Novato"), Atributo(nombre="Vacuna"), Tipo(nombre="Dragón")
        session.add_all([etapa, atributo, tipo])
        session.commit()
        return {"etapa_id": etapa.id, "atributo_id": atributo.id, "tipo_id": tipo.id}


# --------------------------------------------------------------------------
# Login
# --------------------------------------------------------------------------

def test_login_correcto_inicia_la_sesion(bd):
    tai = crear_usuario("Tai")

    usuario = auth_service.iniciar_sesion("tai", "contraseña1")

    assert usuario == tai
    assert sesion.usuario_actual() == tai
    assert sesion.es_admin() is False


def test_login_contrasena_incorrecta_mensaje_generico(bd):
    crear_usuario("Tai")

    with pytest.raises(auth_service.LoginError) as error:
        auth_service.iniciar_sesion("Tai", "otra-contraseña")

    assert str(error.value) == "Usuario o contraseña incorrectos."
    assert sesion.hay_sesion() is False


def test_login_usuario_inexistente_mismo_mensaje(bd):
    with pytest.raises(auth_service.LoginError) as error:
        auth_service.iniciar_sesion("Nadie", "contraseña1")

    assert str(error.value) == "Usuario o contraseña incorrectos."
    assert sesion.hay_sesion() is False


def test_login_campos_vacios(bd):
    with pytest.raises(auth_service.LoginError, match="Introduce el usuario y la contraseña."):
        auth_service.iniciar_sesion("  ", "contraseña1")
    with pytest.raises(auth_service.LoginError, match="Introduce el usuario y la contraseña."):
        auth_service.iniciar_sesion("Tai", "")


def test_cerrar_sesion(bd):
    crear_usuario("Tai")
    auth_service.iniciar_sesion("Tai", "contraseña1")

    auth_service.cerrar_sesion()

    assert sesion.hay_sesion() is False


# --------------------------------------------------------------------------
# Registro
# --------------------------------------------------------------------------

def test_registro_crea_usuario_normal_e_inicia_sesion(bd):
    usuario = auth_service.registrar("Sora", "contraseña1", "contraseña1")

    assert usuario.rol == "usuario"
    assert sesion.usuario_actual() == usuario
    # Con la contraseña nueva se puede volver a entrar.
    auth_service.cerrar_sesion()
    assert auth_service.iniciar_sesion("Sora", "contraseña1") == usuario


def test_registro_errores_por_campo(bd):
    crear_usuario("Sora")

    casos = [
        (("", "contraseña1", "contraseña1"), "nombre"),
        (("Matt", "corta", "corta"), "password"),
        (("Matt", "contraseña1", "contraseña2"), "repetida"),
        (("SORA", "contraseña1", "contraseña1"), "nombre"),  # ya existe
    ]
    for datos, campo in casos:
        with pytest.raises(auth_service.DatosRegistroError) as error:
            auth_service.registrar(*datos)
        assert error.value.campo == campo
    assert sesion.hay_sesion() is False


# --------------------------------------------------------------------------
# Permisos
# --------------------------------------------------------------------------

def test_usuario_normal_no_puede_crear_ni_borrar(catalogo_ids):
    crear_usuario("Tai")
    auth_service.iniciar_sesion("Tai", "contraseña1")

    with pytest.raises(sesion.PermisoDenegadoError):
        digimon_service.crear("Agumon", **catalogo_ids)
    with pytest.raises(sesion.PermisoDenegadoError):
        digimon_service.borrar(1)
    with pytest.raises(sesion.PermisoDenegadoError):
        digimon_service.cargar_datos_ejemplo()
    with pytest.raises(sesion.PermisoDenegadoError):
        usuario_service.listar_usuarios()


def test_sin_sesion_tampoco_se_puede(catalogo_ids):
    with pytest.raises(sesion.PermisoDenegadoError):
        digimon_service.crear("Agumon", **catalogo_ids)


def test_admin_puede_crear_y_borrar(catalogo_ids):
    crear_usuario("Admin", rol="admin")
    auth_service.iniciar_sesion("Admin", "contraseña1")

    agumon = digimon_service.crear("Agumon", **catalogo_ids)

    assert digimon_service.borrar(agumon.id) is True


def test_no_se_puede_quitar_el_ultimo_admin(bd):
    admin = crear_usuario("Admin", rol="admin")
    auth_service.iniciar_sesion("Admin", "contraseña1")

    with pytest.raises(ValueError, match="último administrador"):
        usuario_service.cambiar_rol(admin.id, "usuario")
    assert usuario_repository.obtener_por_id(admin.id).es_admin is True


def test_admin_cambia_el_rol_de_otros_pero_no_el_suyo(bd):
    admin = crear_usuario("Admin", rol="admin")
    izzy = crear_usuario("Izzy", rol="admin")
    tai = crear_usuario("Tai")
    auth_service.iniciar_sesion("Admin", "contraseña1")

    with pytest.raises(ValueError, match="propio rol"):
        usuario_service.cambiar_rol(admin.id, "usuario")
    assert usuario_service.cambiar_rol(izzy.id, "usuario").es_admin is False
    assert usuario_service.cambiar_rol(tai.id, "admin").es_admin is True


# --------------------------------------------------------------------------
# Favoritos del usuario conectado
# --------------------------------------------------------------------------

def test_favoritos_son_de_cada_usuario(catalogo_ids):
    crear_usuario("Tai")
    crear_usuario("Sora")
    agumon = digimon_repository.crear("Agumon", **catalogo_ids)

    auth_service.iniciar_sesion("Tai", "contraseña1")
    assert favorito_service.alternar(agumon.id) is True   # ahora es favorito
    assert [d.nombre for d in favorito_service.mis_favoritos()] == ["Agumon"]

    auth_service.cerrar_sesion()
    auth_service.iniciar_sesion("Sora", "contraseña1")
    assert favorito_service.mis_favoritos() == []          # Sora no ve los de Tai
    assert favorito_service.ids_mis_favoritos() == set()

    auth_service.cerrar_sesion()
    auth_service.iniciar_sesion("Tai", "contraseña1")
    assert favorito_service.alternar(agumon.id) is False  # se desmarca
    assert favorito_service.mis_favoritos() == []


def test_sin_sesion_no_hay_favoritos(catalogo_ids):
    agumon = digimon_repository.crear("Agumon", **catalogo_ids)

    with pytest.raises(sesion.PermisoDenegadoError):
        favorito_service.alternar(agumon.id)
    with pytest.raises(sesion.PermisoDenegadoError):
        favorito_service.mis_favoritos()
