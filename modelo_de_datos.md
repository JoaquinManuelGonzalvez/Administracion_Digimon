# Modelo de datos — Panel de administración de Digimon

**Alternativa elegida:** A (modelo mínimo), decidida el 03/12/2026.
**Motivo:** cumple los requisitos con menos tablas y menos código.

## Diagrama

```mermaid
erDiagram
    ETAPA    ||--o{ DIGIMON  : "clasifica (obligatorio)"
    ATRIBUTO ||--o{ DIGIMON  : "clasifica (obligatorio)"
    TIPO     ||--o{ DIGIMON  : "clasifica (obligatorio)"
    USUARIO  ||--o{ FAVORITO : "marca"
    DIGIMON  ||--o{ FAVORITO : "es marcado en"

    ETAPA {
        int id PK
        string nombre UK
    }
    ATRIBUTO {
        int id PK
        string nombre UK
    }
    TIPO {
        int id PK
        string nombre UK
    }
    DIGIMON {
        int id PK
        string nombre UK "obligatorio"
        text descripcion "opcional"
        int etapa_id FK "obligatorio"
        int atributo_id FK "obligatorio"
        int tipo_id FK "obligatorio"
    }
    USUARIO {
        int id PK
        string nombre_usuario UK
        string password_hash
        string rol "admin o usuario"
    }
    FAVORITO {
        int usuario_id PK, FK
        int digimon_id PK, FK
    }
```

PK = clave primaria · FK = clave foránea · UK = único · `||` uno obligatorio · `|o` cero o uno · `o{` cero o muchos

## Tablas

| Tabla | Campos | Relaciones |
|---|---|---|
| `etapas`, `atributos`, `tipos` | id (PK), nombre (50, único) | 1:N con digimones. Listas fijas que se rellenan con `seed.py` |
| `digimones` | id (PK), nombre (50, único, obligatorio), descripcion, etapa_id (FK, obligatorio), atributo_id (FK, obligatorio), tipo_id (FK, obligatorio) | N:1 con los tres catálogos y N:M con usuarios a través de favoritos |
| `usuarios` | id (PK), nombre_usuario (50, único), password_hash (255), rol (20, por defecto `"usuario"`) | N:M con digimones a través de favoritos |
| `favoritos` | usuario_id + digimon_id (PK compuesta, las dos FK) | Tabla de asociación: la clave compuesta impide favoritos duplicados |

## Valores de los catálogos

- **Etapas:** Bebé, Novato, Campeón, Ultimate, Mega
- **Atributos:** Vacuna, Datos, Virus
- **Tipos:** Dragón, Bestia, Máquina, Pez, Planta/Insecto, Sagrado, Oscuro

## Reglas de borrado

- Al borrar un Digimon o un usuario, se borran sus favoritos (`CASCADE`).
- No se puede borrar una etapa, atributo o tipo que esté en uso (`RESTRICT`).
