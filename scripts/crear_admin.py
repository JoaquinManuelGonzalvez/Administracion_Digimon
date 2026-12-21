"""Crea el primer administrador (requisito 3) pidiendo los datos por teclado.

La contraseña no se escribe en el código ni en el .env: se pide con getpass,
que no muestra lo que se escribe, y se pide dos veces para confirmarla.
Solo se guarda su hash (Argon2id).

Ejecútalo desde la raíz del proyecto, después de crear las tablas:

    python -m scripts.crear_admin
"""

import getpass
import sys

from app.repositories import usuario_repository
from app.services import auth_service


def pedir_nombre() -> str:
    """Pide el nombre del administrador hasta que no esté vacío ni sea demasiado largo."""
    while True:
        nombre = input("Nombre del administrador: ").strip()
        if not nombre:
            print("  El nombre es obligatorio.")
        elif len(nombre) > usuario_repository.LONGITUD_MAXIMA_NOMBRE:
            print(f"  Máximo {usuario_repository.LONGITUD_MAXIMA_NOMBRE} caracteres.")
        else:
            return nombre


def pedir_password() -> str:
    """Pide la contraseña dos veces (sin mostrarla) hasta que sea válida y coincida."""
    while True:
        password = getpass.getpass(
            f"Contraseña (mínimo {auth_service.LONGITUD_MINIMA_PASSWORD} caracteres): "
        )
        try:
            auth_service.validar_password(password)
        except ValueError as error:
            print(f"  {error}")
            continue

        if getpass.getpass("Repite la contraseña: ") != password:
            print("  Las contraseñas no coinciden. Vuelve a intentarlo.")
            continue
        return password


def main() -> int:
    """Crea el administrador. Devuelve 0 si todo va bien y 1 si no se ha creado."""
    print("=== Crear el primer administrador ===\n")
    nombre = pedir_nombre()

    # Se comprueba antes de pedir la contraseña, para no hacerla escribir en balde.
    if usuario_repository.obtener_por_nombre(nombre) is not None:
        print(f"\nYa existe un usuario llamado «{nombre}». No se ha creado ninguno nuevo.")
        return 1

    password = pedir_password()
    try:
        admin = usuario_repository.crear(
            nombre, auth_service.generar_hash(password), rol="admin"
        )
    except ValueError as error:
        print(f"\nNo se ha creado el administrador: {error}")
        return 1

    print(f"\nAdministrador «{admin.nombre_usuario}» creado (id {admin.id}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
