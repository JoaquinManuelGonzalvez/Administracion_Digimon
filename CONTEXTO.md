# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)

## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Fase actual: [Fase 1 - Diseño con la IA]
- Última actualización: [30/11/2026]

## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: [3.13.14]
- Flet: 1.0 (compatible con 1.0). Versión instalada (pip show flet): [1.0.0]
- SQLAlchemy: 2.0.59 (DeclarativeBase, Mapped, mapped_column, select())
- Base de datos actual: [SQLite: archivo xxx.db]  |  Futuro: MariaDB/MySQL
- Sistema operativo / editor: [..]

## 3. PROHIBIDO (sintaxis antigua)
- Flet: ft.app(target=main), ElevatedButton, ft.colors, error_text, page.go, page.open, Dropdown on_change
- SQLAlchemy: declarative_base(), session.query(), sintaxis 1.x
- Si no estás seguro de que algo exista en mi versión, dímelo. No lo inventes.

## 4. Estructura de carpetas
Administracion_Digimon/
├── main.py                 # punto de entrada (configura la página)
├── config.py               # lee la configuración desde .env
├── .env                    # NO se sube a Git (credenciales)
├── .env.example            # plantilla sin datos reales (sí se sube)
├── .gitignore
├── requirements.txt        # versiones fijadas
├── CONTEXTO.md             # contexto para la IA
├── BITACORA.md             # registro del trabajo con IA
├── README.md
├── app/
│   ├── database.py         # engine y sesiones
│   ├── models.py           # modelos SQLAlchemy
│   ├── repositories/       # acceso a datos (CRUD, búsquedas)
│   ├── services/           # lógica de negocio (login, importación API)
│   ├── views/              # pantallas de Flet
│   └── components/         # Reusable UI components
├── scripts/                # seed.py, crear_admin.py...
└── tests/

## 5. Modelo de datos (alternativa A)
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| etapas | id (PK), nombre (único) | 1:N con digimones |
| atributos | id (PK), nombre (único) | 1:N con digimones |
| tipos | id (PK), nombre (único) | 1:N con digimones |
| digimones | id (PK), nombre (único, obligatorio), descripcion, etapa_id (FK, opcional), atributo_id (FK, obligatorio), tipo_id (FK, obligatorio) | N:1 con etapas, atributos y tipos; N:M con usuarios a través de favoritos |
| usuarios | id (PK), nombre_usuario (único), password_hash, rol ("admin" o "usuario") | N:M con digimones a través de favoritos |
| favoritos | usuario_id (PK, FK), digimon_id (PK, FK) | Tabla de asociación (Table + relationship secondary) |

Reglas de borrado:
- Al borrar un Digimon se borran sus favoritos (ondelete="CASCADE").
- No se puede borrar una etapa, atributo o tipo en uso (RESTRICT).

## 6. Decisiones tomadas
- 03/12/26 Modelo de datos: alternativa A (rol como columna, favoritos como tabla de asociación) - cumple los requisitos con menos tablas y menos código; la N:M con secondary es la más sencilla para empezar con el ORM

## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views) NO importa SQLAlchemy: solo usa repositorios
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)

## 8. Estado actual
- Hecho: [..]
- Funciona: [..]
- Errores abiertos: [..]

## 9. Siguiente tarea
- [objetivo concreto de la próxima iteración]

## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)
