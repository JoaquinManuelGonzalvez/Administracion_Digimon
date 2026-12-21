"""Pruebas de app/services/auth_service.py: hash y verificación de contraseñas.

No usan la base de datos: solo comprueban el hash con Argon2id.

Ejecuta desde la raíz del proyecto:  python -m pytest -v
"""

import pytest

from app.services import auth_service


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
