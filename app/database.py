"""Conexión a la base de datos: engine, fábrica de sesiones y clase Base.

Este es el único archivo que crea la conexión. El resto de la aplicación
pide sesiones a ``SessionLocal`` y nunca crea su propio engine.
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import DATABASE_URL

# La URL viene de config.py (que la lee del .env). Este archivo no sabe si
# la base de datos es SQLite o MariaDB: solo recibe una URL.
# echo=True muestra en la terminal todo el SQL que genera SQLAlchemy.
engine = create_engine(DATABASE_URL, echo=True)

# Fábrica de sesiones: cada llamada a SessionLocal() abre una sesión nueva,
# que equivale a una transacción (BEGIN ... COMMIT / ROLLBACK).
SessionLocal = sessionmaker(bind=engine)


if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, registro_conexion):
        """Activa las claves foráneas en cada conexión nueva a SQLite.

        SQLite no comprueba las FOREIGN KEY (ni ON DELETE CASCADE/RESTRICT)
        si no se ejecuta este PRAGMA. MariaDB las comprueba siempre, por eso
        solo se registra cuando la base de datos es SQLite.
        """
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


class Base(DeclarativeBase):
    """Clase base de la que heredan todos los modelos.

    Guarda en ``Base.metadata`` la descripción de todas las tablas, lo que
    permite crearlas todas a la vez con ``Base.metadata.create_all(engine)``.
    """
