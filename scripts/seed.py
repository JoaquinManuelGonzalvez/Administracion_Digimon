"""Carga los datos iniciales: catálogos fijos y Digimon de ejemplo.

Usa el mismo servicio que el botón «Cargar datos de ejemplo» de la aplicación
(app/services/datos_iniciales.py). Es idempotente: solo inserta lo que falte,
así que se puede ejecutar varias veces.

Ejecútalo desde la raíz del proyecto, después de crear las tablas:

    python -m scripts.crear_tablas
    python -m scripts.seed
"""

from app.services.datos_iniciales import cargar_datos_iniciales


if __name__ == "__main__":
    resultado = cargar_datos_iniciales()
    print(f"\n{resultado.resumen()}")
