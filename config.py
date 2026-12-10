"""Configuración de la aplicación, leída desde el archivo .env.

Es el único sitio que sabe a qué base de datos conectarse. Para pasar de
SQLite a MariaDB solo hay que cambiar DATABASE_URL en el .env.
"""

import os

from dotenv import load_dotenv

# Carga las variables del archivo .env de la raíz del proyecto.
load_dotenv()

# URL de conexión a la base de datos. Si no está en el .env, se usa SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///digimon.db")
