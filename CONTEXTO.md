# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)

## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Fase actual: Fase 7 - Login, usuarios y permisos (con favoritos como ampliación nuestra en la 7.3)
- Última actualización: 21/12/2026

## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: 3.13.14
- Flet: 1.0 (compatible con 1.0). Versión instalada (pip show flet): 1.0.0
- SQLAlchemy: 2.0.59 (DeclarativeBase, Mapped, mapped_column, select())
- python-dotenv: para leer el .env desde config.py
- pytest: pruebas en tests/ (python -m pytest -v)
- argon2-cffi: hash de contraseñas con Argon2id (pip show argon2-cffi): 25.1.0
- Base de datos actual: SQLite (archivo digimon.db)  |  Futuro: MariaDB/MySQL
- Sistema operativo / editor: Windows / VS Code (terminal PowerShell)
- Entorno virtual: carpeta `env` en la raíz del proyecto

## 3. PROHIBIDO (sintaxis antigua)
- Flet: ft.app(target=main), ElevatedButton, ft.colors, error_text, page.go, page.open, Dropdown on_change
- SQLAlchemy: declarative_base(), session.query(), sintaxis 1.x
- Si no estás seguro de que algo exista en mi versión, dímelo. No lo inventes.

## 4. Estructura de carpetas
```text
Administracion_Digimon/
├── main.py                      # arranca Flet y muestra la primera pantalla (login)
├── config.py                    # lee .env y expone DATABASE_URL y demás ajustes
├── digimon.db                   # base de datos SQLite (se genera sola, NO se sube a Git)
├── .env                         # DATABASE_URL real y credenciales (NO se sube)
├── .env.example                 # mismas variables sin valores reales (sí se sube)
├── .gitignore
├── requirements.txt
├── CONTEXTO.md
├── BITACORA.md
├── README.md
├── modelo_de_datos.md           # diagrama y descripción del modelo de datos
├── env/                         # entorno virtual (ignorado por Git)
├── app/
│   ├── __init__.py
│   ├── database.py              # engine, fábrica de sesiones y Base (DeclarativeBase)
│   ├── models.py                # Etapa, Atributo, Tipo, Digimon, Usuario y tabla favoritos
│   ├── schemas.py               # objetos simples (dataclasses) que reciben las pantallas
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── catalogo_repository.py   # leer etapas, atributos y tipos (para los desplegables)
│   │   ├── digimon_repository.py    # CRUD, buscar() con filtros y buscar_pagina() con orden y paginación
│   │   ├── usuario_repository.py    # crear, buscar, listar, cambiar rol, contar admins y credenciales para el login
│   │   └── favorito_repository.py   # marcar, desmarcar e ids de los favoritos de un usuario
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py      # hash Argon2id, login (mensaje genérico), registro y cierre de sesión
│   │   ├── digimon_service.py   # crear, editar, borrar y cargar datos de ejemplo (solo admin)
│   │   ├── usuario_service.py   # listar usuarios y cambiar rol (solo admin, reglas del último admin)
│   │   ├── favorito_service.py  # favoritos del usuario conectado
│   │   ├── datos_iniciales.py   # catálogos fijos y Digimon de ejemplo (idempotente)
│   │   └── sesion.py            # usuario conectado (UsuarioDTO), requerir_sesion() y requerir_admin()
│   ├── views/
│   │   ├── __init__.py
│   │   ├── login_view.py
│   │   ├── registro_view.py
│   │   ├── digimon_lista_view.py    # listado con búsqueda, filtros, orden y paginación
│   │   ├── digimon_form_view.py     # crear y editar (solo admin)
│   │   ├── favoritos_view.py
│   │   └── usuarios_view.py         # lista de usuarios y cambio de rol (solo admin)
│   └── components/
│       ├── __init__.py
│       ├── tabla_paginada.py        # ControlesPaginacion: Anterior, Siguiente y «Página X de Y»
│       ├── barra_filtros.py         # BarraFiltros: texto, desplegables con «Todas», Buscar y Limpiar
│       ├── dialogo_confirmacion.py  # «¿Seguro que quieres borrar…?»
│       └── barra_navegacion.py      # menú que muestra solo las opciones del rol
├── scripts/
│   ├── crear_tablas.py          # crea las tablas en la base de datos configurada
│   ├── seed.py                  # carga los datos iniciales usando services/datos_iniciales.py
│   ├── crear_admin.py           # crea el primer administrador pidiendo la contraseña con getpass (requisito 3)
│   └── probar_orm.py            # prueba del ORM: crea tablas, inserta datos y prueba el CRUD
└── tests/
    ├── test_repositories.py     # prueba los repositorios con una base de datos de prueba
    ├── test_datos_iniciales.py  # prueba que la carga de datos iniciales es idempotente
    └── test_auth_service.py     # prueba el hash, el login, el registro, los permisos y los favoritos
```

## 5. Modelo de datos (alternativa A)
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| etapas | id (PK), nombre (50, único) | 1:N con digimones |
| atributos | id (PK), nombre (50, único) | 1:N con digimones |
| tipos | id (PK), nombre (50, único) | 1:N con digimones |
| digimones | id (PK), nombre (50, único, obligatorio), descripcion (texto), etapa_id (FK, obligatorio), atributo_id (FK, obligatorio), tipo_id (FK, obligatorio) | N:1 con etapas, atributos y tipos; N:M con usuarios a través de favoritos |
| usuarios | id (PK), nombre_usuario (50, único), password_hash (255), rol (20, "admin" o "usuario", por defecto "usuario") | N:M con digimones a través de favoritos |
| favoritos | usuario_id (PK, FK), digimon_id (PK, FK) | Tabla de asociación (Table + relationship secondary) |

Valores de los catálogos (fijos, en app/services/datos_iniciales.py):
- Etapas: Bebé, Novato, Campeón, Ultimate, Mega
- Atributos: Vacuna, Datos, Virus
- Tipos: Dragón, Bestia, Máquina, Pez, Planta/Insecto, Sagrado, Oscuro

Reglas de borrado:
- Al borrar un Digimon o un usuario se borran sus favoritos (ondelete="CASCADE").
- No se puede borrar una etapa, atributo o tipo en uso (RESTRICT).

## 6. Decisiones tomadas
- 30/11/26 El entorno virtual se llama `env` - el nombre `.env` está reservado para las credenciales
- 30/11/26 La aplicación arranca con `ft.run(main)` - `ft.app(target=main)` es sintaxis antigua
- 03/12/26 Modelo de datos: alternativa A (rol como columna, favoritos como tabla de asociación) - cumple los requisitos con menos tablas y menos código; la N:M con secondary es la más sencilla para empezar con el ORM
- 10/12/26 Estructura por capas (views → services → repositories → models) - la interfaz no usa SQLAlchemy y el cambio a MariaDB solo afecta al .env
- 10/12/26 DATABASE_URL se lee del .env en config.py - pasar a MariaDB solo requiere cambiar esa línea y añadir el driver
- 10/12/26 SQLAlchemy actualizado de 2.0.0 a 2.0.59 - la 2.0.0 no funciona con Python 3.13
- 10/12/26 En SQLite se activa PRAGMA foreign_keys=ON en database.py - si no, SQLite no aplica CASCADE ni RESTRICT
- 10/12/26 Cada pantalla es una clase sencilla con un método construir() que devuelve sus controles - no hereda de controles de Flet, es más fácil de entender
- 10/12/26 La barra lateral (NavigationRail) está de momento en main.py - pasará a components/barra_navegacion.py cuando haya login y roles
- 18/12/26 Los repositorios devuelven dataclasses de schemas.py (DigimonDTO, CatalogoDTO) - las vistas no dependen del ORM
- 18/12/26 Los nombres de Digimon se comparan sin distinguir mayúsculas - SQLite y MariaDB se comportan igual
- 18/12/26 Un solo formulario (DigimonFormView) para crear y editar; se edita con un lápiz en la columna Acciones - es lo más claro y ahí irá también borrar
- 18/12/26 La etapa pasa a ser obligatoria y los catálogos tienen valores fijos - decisión del equipo
- 18/12/26 Errores en el formulario: propiedad error en TextField y error_text en Dropdown - el Dropdown de Flet 1.0 usa error_text
- 18/12/26 El repositorio lanza NombreRepetidoError (un tipo de ValueError) si el nombre ya existe - el formulario lo muestra debajo del nombre y el resto de errores aparte
- 18/12/26 Diálogos y avisos se abren con page.show_dialog() y se cierran con page.pop_dialog() (también el SnackBar) - page.open es sintaxis antigua
- 18/12/26 El borrado pide confirmación con DialogoConfirmacion (app/components), un AlertDialog modal reutilizable, y al terminar muestra un SnackBar - evita borrar por error y sirve para otras pantallas
- 18/12/26 Las tablas se crean con scripts/crear_tablas.py y los datos iniciales con scripts/seed.py - si cambia el modelo, se borra digimon.db y se vuelven a ejecutar
- 18/12/26 Catálogos fijos de solo lectura (listar_* en catalogo_repository.py), sin pantalla de gestión - sus valores no cambian una vez creados (opción A frente a gestionarlos desde la aplicación)
- 18/12/26 Los desplegables guardan el id como clave y muestran el nombre; no usan eventos (el valor se lee al guardar) - en digimones solo se guarda el id (FK)
- 18/12/26 Los datos iniciales (catálogos y 10 Digimon de ejemplo) se cargan con un servicio idempotente, app/services/datos_iniciales.py, que usan scripts/seed.py y el botón «Cargar datos de ejemplo» - un solo código, solo inserta lo que falta, en una única transacción
- 21/12/26 Búsqueda y filtros en digimon_repository.buscar(): texto (parte del nombre, sin distinguir mayúsculas), etapa, atributo y tipo; cada filtro es opcional y se añade con su .where() solo si tiene valor (se combinan con AND) - la vista y la barra no filtran en Python ni importan SQLAlchemy
- 21/12/26 Orden por Nombre, Etapa (por id = orden de evolución), Atributo y Tipo (por su nombre, con JOIN propio); los empates se deshacen por nombre - el orden es siempre el mismo y la paginación no repite ni pierde Digimon
- 21/12/26 Paginación en la consulta (LIMIT/OFFSET) con buscar_pagina(), 15 por página (TAMANO_PAGINA); devuelve PaginaDigimon (digimones, total, página, total de páginas) con dos consultas: count(*) y la página - el total no se puede saber con LIMIT
- 21/12/26 Al buscar, filtrar u ordenar se vuelve a la página 1; si la página pedida no existe se devuelve la última - evita páginas vacías tras borrar
- 21/12/26 Ordenación en la tabla con DataTable.sort_column_index y sort_ascending y DataColumn.on_sort (ft.DataColumnSortEvent: column_index y ascending) - es lo que usa Flet 1.0
- 21/12/26 MariaDB: crear la base de datos con CHARACTER SET utf8mb4 y COLLATE utf8mb4_uca1400_ai_ci (sin distinguir mayúsculas ni tildes) - búsqueda, UNIQUE y orden siguen las mismas reglas en cualquier instalación
- 21/12/26 Diferencias conocidas con SQLite (desarrollo): «dragon» no encuentra «Dragón», «Ángel» y «ángel» pueden coexistir, y el orden pone mayúsculas antes que minúsculas y las tildes al final - se acepta; en MariaDB el comportamiento es el bueno
- 21/12/26 Las comprobaciones de nombre repetido se hacen en la base de datos (func.lower) - siguen la collation de cada base de datos y coinciden con su UNIQUE
- 21/12/26 Contraseñas con argon2-cffi (Argon2id, PasswordHasher con parámetros por defecto), nunca un cifrado propio ni MD5/SHA-256; passlib descartada (no funciona en Python 3.13) - Argon2id es la primera recomendación de OWASP y la biblioteca añade la sal sola
- 21/12/26 UsuarioDTO no lleva el hash; solo usuario_repository.obtener_credenciales() lo devuelve (CredencialesUsuario, definida en el repositorio) y solo la usa auth_service - el hash nunca llega a la interfaz
- 21/12/26 El primer administrador se crea con scripts/crear_admin.py pidiendo la contraseña con getpass (dos veces, mínimo 8 caracteres); si el usuario existe, solo avisa - la contraseña no queda en el código ni en el .env
- 21/12/26 El usuario conectado se guarda en app/services/sesion.py - las vistas se recrean en cada cambio de sección y los servicios también necesitan saber quién es
- 21/12/26 Los permisos se comprueban en los servicios (sesion.requerir_admin() en digimon_service y usuario_service) además de ocultar botones y la pestaña Usuarios; las vistas escriben a través de los servicios - ocultar un botón no impide la operación
- 21/12/26 Login: «Usuario o contraseña incorrectos.» tanto si el usuario no existe como si la contraseña falla, y se verifica contra un hash de relleno cuando no existe - no se revela qué usuarios hay ni por el mensaje ni por el tiempo
- 21/12/26 El registro siempre crea rol «usuario» y deja la sesión iniciada - el rol no es un parámetro del registro
- 21/12/26 No se puede quitar el rol al último administrador, y un administrador no puede cambiar su propio rol - nadie se queda sin poder administrar
- 21/12/26 Ampliación nuestra en la 7.3 (no la pedía el cuaderno): favoritos por usuario (requisito 12). El usuario se toma siempre de la sesión; la lista usa digimon_repository.buscar(favoritos_de=...) (EXISTS) y el corazón de la tabla usa los ids en una sola consulta - nadie toca favoritos ajenos y no hay una consulta por fila
- 21/12/26 Con echo=True se ve el hash en los INSERT de usuarios - no compartir esa salida; más adelante, poder desactivar echo desde el .env

## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views) NO importa SQLAlchemy: solo usa repositorios
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)
- Los scripts se ejecutan desde la raíz con `python -m scripts.nombre_script`

## 8. Estado actual
- Hecho: fases 0 a 6 (entorno, modelo, CRUD, catálogos, datos iniciales, búsqueda, filtros, orden y paginación); fase 7: hash de contraseñas con Argon2id, usuario_repository, crear_admin.py, login y registro, sesión, permisos por rol en interfaz y servicios, pantalla Usuarios con cambio de rol y, como ampliación nuestra en la 7.3, favoritos por usuario
- Funciona: python -m pytest -v (60 pruebas en verde); python -m scripts.crear_admin crea el primer administrador; python main.py empieza por el login y muestra a cada rol solo sus opciones
- Errores abiertos: ninguno

## 9. Siguiente tarea
- [objetivo del cuaderno de la fase 8]

## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)
