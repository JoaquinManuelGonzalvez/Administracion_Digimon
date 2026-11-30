# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)

## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Fase actual: [Fase N - nombre]
- Última actualización: [fecha]

## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: [3.13.14]
- Flet: 1.0 (compatible con 1.0). Versión instalada (pip show flet): [1.0.0]
- SQLAlchemy: 2.0.0 (DeclarativeBase, Mapped, mapped_column, select())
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

## 5. Modelo de datos
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| [..]  | [..]               | [..]       |

## 6. Decisiones tomadas
- [fecha] [decisión] - [motivo]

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
