"""Crea en la base de datos configurada (DATABASE_URL del .env) las tablas que falten.

No borra ni modifica tablas que ya existen. Ejecútalo desde la raíz del proyecto:

    python -m scripts.crear_tablas
"""

from app import models  # noqa: F401  (registra las tablas en Base.metadata)
from app.database import Base, engine


def crear_tablas() -> None:
    """Crea todas las tablas definidas en app/models.py que todavía no existan."""
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    crear_tablas()
    print("\nTablas creadas (o ya existían).")
