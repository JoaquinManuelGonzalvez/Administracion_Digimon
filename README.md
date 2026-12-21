# Panel de administración de Digimon

Aplicación de escritorio para gestionar un catálogo de Digimon, con inicio de sesión, roles de usuario, búsqueda y favoritos. Proyecto de clase hecho con **Flet** (interfaz) y **SQLAlchemy** (ORM), con la ayuda de la IA como tutor y compañero de programación.

## Funcionalidades

- **Inicio de sesión y registro.** Cualquier persona puede crear una cuenta, que siempre es de usuario normal. Las contraseñas se guardan con hash Argon2id, nunca en texto plano.
- **Dos roles:**
  - **Usuario:** consulta el listado de Digimon y guarda sus propios favoritos.
  - **Administrador:** además, crea, edita y borra Digimon, carga datos de ejemplo y gestiona el rol de los usuarios.
- **Listado de Digimon** con búsqueda por nombre, filtros combinables por etapa, atributo y tipo, orden por columnas y paginación.
- **Formulario** para crear y editar, con validación, y **borrado** con confirmación.
- **Favoritos** por usuario: cada uno marca los suyos con un corazón.
- **Catálogos fijos** de etapas, atributos y tipos, y **datos de ejemplo** que se pueden cargar varias veces sin duplicar nada.

## Tecnologías

| Herramienta | Versión | Para qué |
|---|---|---|
| Python | 3.13 | Lenguaje |
| Flet | 1.0 | Interfaz de escritorio |
| SQLAlchemy | 2.0.59 | ORM, en estilo 2.0 |
| SQLite | (incluido en Python) | Base de datos en desarrollo |
| argon2-cffi | 25.1.0 | Hash de contraseñas (Argon2id) |
| python-dotenv | 1.2.4 | Leer la configuración del `.env` |
| pytest | 9.2.0 | Pruebas automáticas |

Las versiones exactas están fijadas en `requirements.txt`.

## Estructura

```text
Administracion_Digimon/
├── main.py             # punto de entrada: login y ventana principal
├── config.py           # lee la configuración del .env
├── app/
│   ├── models.py       # modelos de SQLAlchemy
│   ├── schemas.py      # datos simples que reciben las pantallas
│   ├── repositories/   # acceso a la base de datos
│   ├── services/       # lógica: login, permisos, favoritos, datos iniciales
│   ├── views/          # pantallas de Flet
│   └── components/     # piezas de interfaz reutilizables
├── scripts/            # crear tablas, cargar datos, crear el administrador
└── tests/              # pruebas con pytest
```

La interfaz nunca accede directamente a la base de datos: las pantallas usan servicios y repositorios, y los permisos se comprueban también en los servicios. La estructura completa y las decisiones de diseño están en [`CONTEXTO.md`](CONTEXTO.md), y el modelo de datos, en [`modelo_de_datos.md`](modelo_de_datos.md).

## Instalación

Los comandos son para la terminal de Windows (PowerShell), desde la carpeta del proyecto.

1. **Clonar el repositorio:**
   ```
   git clone https://github.com/JoaquinManuelGonzalvez/Administracion_Digimon.git
   cd Administracion_Digimon
   ```
2. **Crear y activar el entorno virtual:**
   ```
   python -m venv env
   env\Scripts\Activate.ps1
   ```
   Si Windows no deja ejecutar el script, antes: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
3. **Instalar las dependencias:**
   ```
   pip install -r requirements.txt
   ```
4. **Crear el archivo `.env`** copiando la plantilla:
   ```
   Copy-Item .env.example .env
   ```
   Por defecto usa SQLite, con el archivo `digimon.db` en la raíz del proyecto.

## Preparar la base de datos

```
python -m scripts.crear_tablas      # crea las tablas
python -m scripts.seed              # carga los catálogos y 10 Digimon de ejemplo
python -m scripts.crear_admin       # crea el primer administrador
```

`crear_admin` pide el nombre y la contraseña por teclado. La contraseña no se ve al escribirla y no se guarda en ningún archivo, solo su hash.

## Ejecutar la aplicación

```
python main.py
```

Se abre la pantalla de inicio de sesión. Entra con el administrador que acabas de crear, o pulsa «Crear cuenta» para registrar un usuario normal.

## Pruebas

```
python -m pytest -v
```

Las pruebas usan una base de datos temporal, así que no modifican `digimon.db`.

## Pasar a MariaDB

Solo hay que cambiar la configuración, no el código:

1. Crear la base de datos con el juego de caracteres y la intercalación acordados:
   ```sql
   CREATE DATABASE digimon CHARACTER SET utf8mb4 COLLATE utf8mb4_uca1400_ai_ci;
   ```
2. Instalar el driver de MariaDB/MySQL para Python (por ejemplo, PyMySQL) y añadirlo a `requirements.txt`.
3. Cambiar `DATABASE_URL` en el `.env`, por ejemplo:
   ```
   DATABASE_URL=mysql+pymysql://usuario:contraseña@localhost/digimon?charset=utf8mb4
   ```
4. Volver a ejecutar `crear_tablas`, `seed` y `crear_admin`.

Las diferencias de comportamiento conocidas entre SQLite y MariaDB (mayúsculas, tildes y orden alfabético) están anotadas en `CONTEXTO.md`.

## Documentación del proyecto

- [`CONTEXTO.md`](CONTEXTO.md): versiones, estructura, modelo, decisiones tomadas y estado actual.
- [`BITACORA.md`](BITACORA.md): registro de cada fase del trabajo con la IA.
- [`modelo_de_datos.md`](modelo_de_datos.md): diagrama entidad-relación y descripción de las tablas.

## Autores

- Joaquín Manuel Gonzálvez Gómez
- Jesus Gonzálvez Rubio

Proyecto de 2.º ASIR · Curso 2026-2027
