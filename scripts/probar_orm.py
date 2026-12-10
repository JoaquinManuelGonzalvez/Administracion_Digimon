"""Script de prueba del ORM: crea las tablas, inserta datos y prueba el CRUD.

Operaciones que se prueban:
    1. Listar todos los Digimon.
    2. Buscar por parte del nombre.
    3. Filtrar por etapa (con JOIN).
    4. Actualizar un Digimon.
    5. Borrar un Digimon (y sus favoritos).

Antes de cada operación se imprime el SQL que escribirías a mano, y justo
debajo aparece el SQL que genera SQLAlchemy (gracias a echo=True), para
poder compararlos.

Ejecútalo desde la raíz del proyecto con el entorno virtual activado:

    python -m scripts.probar_orm

Se puede ejecutar varias veces: los datos de prueba solo se insertan si no
existen.
"""

from datetime import datetime

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Atributo, Digimon, Etapa, Tipo, Usuario

# (nombre, etapa, atributo, tipo, descripción). Tsunomon no tiene etapa a
# propósito, para ver qué pasa con un campo opcional en el JOIN.
DIGIMON_PRUEBA = [
    ("Agumon", "Novato", "Vacuna", "Reptil", "Digimon reptil de prueba."),
    ("Gabumon", "Novato", "Datos", "Bestia", "Digimon bestia de prueba."),
    ("Greymon", "Campeón", "Vacuna", "Dinosaurio", "Digimon dinosaurio de prueba."),
    ("Tsunomon", None, "Datos", "Bestia", "Digimon sin etapa asignada."),
]


def titulo(texto: str, sql_a_mano: str) -> None:
    """Imprime la cabecera de una operación con el SQL escrito a mano."""
    print("\n" + "=" * 70)
    print(texto)
    print("-" * 70)
    print("SQL que escribirías a mano:")
    print(f"    {sql_a_mano}")
    print("-" * 70)
    print("SQL que genera SQLAlchemy (echo=True):")


def obtener_o_crear(session, modelo, nombre: str):
    """Devuelve el registro del catálogo con ese nombre; si no existe, lo crea."""
    registro = session.scalar(select(modelo).where(modelo.nombre == nombre))
    if registro is None:
        registro = modelo(nombre=nombre)
        session.add(registro)
    return registro


def crear_tablas() -> None:
    """Crea en la base de datos las tablas que todavía no existan."""
    print("\n=== PREPARACIÓN: crear tablas ===")
    Base.metadata.create_all(engine)


def insertar_datos_prueba() -> None:
    """Inserta los Digimon de prueba, sus catálogos y un usuario con un favorito."""
    print("\n=== PREPARACIÓN: insertar datos de prueba (si no existen) ===")
    with SessionLocal() as session:
        for nombre, etapa, atributo, tipo, descripcion in DIGIMON_PRUEBA:
            existe = session.scalar(select(Digimon).where(Digimon.nombre == nombre))
            if existe:
                continue
            session.add(
                Digimon(
                    nombre=nombre,
                    descripcion=descripcion,
                    etapa=obtener_o_crear(session, Etapa, etapa) if etapa else None,
                    atributo=obtener_o_crear(session, Atributo, atributo),
                    tipo=obtener_o_crear(session, Tipo, tipo),
                )
            )

        usuario = session.scalar(select(Usuario).where(Usuario.nombre_usuario == "prueba"))
        if usuario is None:
            agumon = session.scalar(select(Digimon).where(Digimon.nombre == "Agumon"))
            # Hash ficticio: el hash real se generará en auth_service.py.
            usuario = Usuario(nombre_usuario="prueba", password_hash="hash-ficticio-no-real")
            usuario.favoritos.append(agumon)
            session.add(usuario)

        session.commit()


def listar_todos() -> None:
    """1. Lista todos los Digimon ordenados por nombre."""
    titulo(
        "1. LISTAR TODOS LOS DIGIMON",
        "SELECT * FROM digimones ORDER BY nombre;",
    )
    with SessionLocal() as session:
        consulta = select(Digimon).order_by(Digimon.nombre)
        digimones = session.scalars(consulta).all()

        print("\nResultado:")
        for digimon in digimones:
            print(f"  - {digimon.nombre}")


def buscar_por_nombre(texto: str) -> None:
    """2. Busca los Digimon cuyo nombre contiene el texto (sin distinguir mayúsculas)."""
    titulo(
        f"2. BUSCAR POR NOMBRE QUE CONTENGA '{texto}'",
        f"SELECT * FROM digimones WHERE nombre LIKE '%{texto}%' ORDER BY nombre;",
    )
    with SessionLocal() as session:
        consulta = (
            select(Digimon)
            .where(Digimon.nombre.ilike(f"%{texto}%"))
            .order_by(Digimon.nombre)
        )
        digimones = session.scalars(consulta).all()

        print("\nResultado:")
        for digimon in digimones:
            print(f"  - {digimon.nombre}")


def filtrar_por_etapa(nombre_etapa: str) -> None:
    """3. Muestra los Digimon de una etapa, uniendo digimones con etapas (JOIN)."""
    titulo(
        f"3. FILTRAR POR ETAPA '{nombre_etapa}' (JOIN)",
        "SELECT d.* FROM digimones d JOIN etapas e ON e.id = d.etapa_id "
        f"WHERE e.nombre = '{nombre_etapa}' ORDER BY d.nombre;",
    )
    with SessionLocal() as session:
        consulta = (
            select(Digimon)
            .join(Digimon.etapa)
            .where(Etapa.nombre == nombre_etapa)
            .order_by(Digimon.nombre)
        )
        digimones = session.scalars(consulta).all()

        print("\nResultado:")
        for digimon in digimones:
            print(f"  - {digimon.nombre}")


def actualizar_descripcion(nombre: str) -> None:
    """4. Cambia la descripción de un Digimon."""
    # Se incluye la hora para que el valor cambie en cada ejecución; si se
    # asigna el mismo valor que ya tenía, SQLAlchemy no lanza el UPDATE.
    nueva = f"Descripción actualizada el {datetime.now():%d/%m/%Y a las %H:%M:%S}."
    titulo(
        f"4. ACTUALIZAR LA DESCRIPCIÓN DE {nombre}",
        f"UPDATE digimones SET descripcion = '{nueva}' WHERE nombre = '{nombre}';",
    )
    with SessionLocal() as session:
        digimon = session.scalar(select(Digimon).where(Digimon.nombre == nombre))
        if digimon is None:
            print(f"\nNo existe ningún Digimon llamado {nombre}.")
            return

        digimon.descripcion = nueva
        session.commit()
        print(f"\nResultado: {nombre} tiene ahora la descripción «{nueva}»")


def borrar_digimon(nombre: str) -> None:
    """5. Crea un Digimon temporal marcado como favorito y después lo borra."""
    print(f"\n=== PREPARACIÓN: crear {nombre} y marcarlo como favorito ===")
    with SessionLocal() as session:
        if session.scalar(select(Digimon).where(Digimon.nombre == nombre)) is None:
            temporal = Digimon(
                nombre=nombre,
                descripcion="Digimon temporal para probar el borrado.",
                etapa=obtener_o_crear(session, Etapa, "Campeón"),
                atributo=obtener_o_crear(session, Atributo, "Virus"),
                tipo=obtener_o_crear(session, Tipo, "Molusco"),
            )
            usuario = session.scalar(select(Usuario).where(Usuario.nombre_usuario == "prueba"))
            usuario.favoritos.append(temporal)
            session.commit()

    titulo(
        f"5. BORRAR {nombre}",
        f"DELETE FROM digimones WHERE nombre = '{nombre}';  "
        "-- sus favoritos se borran por ON DELETE CASCADE",
    )
    with SessionLocal() as session:
        digimon = session.scalar(select(Digimon).where(Digimon.nombre == nombre))
        session.delete(digimon)
        session.commit()
        print(f"\nResultado: {nombre} borrado, junto con sus filas en favoritos.")


if __name__ == "__main__":
    crear_tablas()
    insertar_datos_prueba()
    listar_todos()
    buscar_por_nombre("GU")
    filtrar_por_etapa("Novato")
    actualizar_descripcion("Agumon")
    borrar_digimon("Numemon")