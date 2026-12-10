"""Modelos SQLAlchemy del panel de administración de Digimon (alternativa A).

Tablas: etapas, atributos, tipos, digimones, usuarios y favoritos.
Ver la sección 5 de CONTEXTO.md y modelo_de_datos.md.
"""

from typing import Optional

from sqlalchemy import CheckConstraint, Column, ForeignKey, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# Tabla de asociación para la relación N:M entre usuarios y digimones.
# No es una clase porque solo guarda las dos claves foráneas; juntas forman
# la clave primaria compuesta, que impide marcar dos veces el mismo favorito.
tabla_favoritos = Table(
    "favoritos",
    Base.metadata,
    Column(
        "usuario_id",
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "digimon_id",
        ForeignKey("digimones.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Etapa(Base):
    """Etapa de un Digimon (Bebé, Novato, Campeón...). Lista fija."""

    __tablename__ = "etapas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)

    # passive_deletes="all": el ORM no pone a NULL el etapa_id de los
    # digimones al borrar una etapa; deja que la base de datos aplique
    # RESTRICT y rechace el borrado si la etapa está en uso.
    digimones: Mapped[list["Digimon"]] = relationship(
        back_populates="etapa", passive_deletes="all"
    )

    def __repr__(self) -> str:
        return f"Etapa(id={self.id}, nombre={self.nombre!r})"


class Atributo(Base):
    """Atributo de un Digimon (Vacuna, Datos, Virus, Libre). Lista fija."""

    __tablename__ = "atributos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)

    digimones: Mapped[list["Digimon"]] = relationship(
        back_populates="atributo", passive_deletes="all"
    )

    def __repr__(self) -> str:
        return f"Atributo(id={self.id}, nombre={self.nombre!r})"


class Tipo(Base):
    """Tipo de un Digimon (Dragón, Bestia, Ángel...). Lista fija."""

    __tablename__ = "tipos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)

    digimones: Mapped[list["Digimon"]] = relationship(
        back_populates="tipo", passive_deletes="all"
    )

    def __repr__(self) -> str:
        return f"Tipo(id={self.id}, nombre={self.nombre!r})"


class Digimon(Base):
    """Un Digimon con su etapa (opcional), atributo y tipo (obligatorios)."""

    __tablename__ = "digimones"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)
    descripcion: Mapped[str | None] = mapped_column(Text)

    # Claves foráneas: son las columnas reales de la tabla.
    etapa_id: Mapped[int | None] = mapped_column(
        ForeignKey("etapas.id", ondelete="RESTRICT")
    )
    atributo_id: Mapped[int] = mapped_column(
        ForeignKey("atributos.id", ondelete="RESTRICT")
    )
    tipo_id: Mapped[int] = mapped_column(
        ForeignKey("tipos.id", ondelete="RESTRICT")
    )

    # Relaciones: no crean columnas, permiten navegar (digimon.etapa.nombre).
    etapa: Mapped[Optional["Etapa"]] = relationship(back_populates="digimones")
    atributo: Mapped["Atributo"] = relationship(back_populates="digimones")
    tipo: Mapped["Tipo"] = relationship(back_populates="digimones")

    # Usuarios que tienen este Digimon como favorito (N:M).
    usuarios_favorito: Mapped[list["Usuario"]] = relationship(
        secondary=tabla_favoritos, back_populates="favoritos"
    )

    def __repr__(self) -> str:
        return f"Digimon(id={self.id}, nombre={self.nombre!r})"


class Usuario(Base):
    """Usuario de la aplicación, con rol "admin" o "usuario"."""

    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint("rol IN ('admin', 'usuario')", name="ck_usuarios_rol"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_usuario: Mapped[str] = mapped_column(String(50), unique=True)
    # Solo se guarda el hash de la contraseña, nunca la contraseña.
    password_hash: Mapped[str] = mapped_column(String(255))
    # Las cuentas nuevas son siempre "usuario" (requisito 2).
    rol: Mapped[str] = mapped_column(
        String(20), default="usuario", server_default="usuario"
    )

    # Digimon marcados como favoritos por este usuario (N:M).
    favoritos: Mapped[list["Digimon"]] = relationship(
        secondary=tabla_favoritos, back_populates="usuarios_favorito"
    )

    def __repr__(self) -> str:
        return f"Usuario(id={self.id}, nombre_usuario={self.nombre_usuario!r}, rol={self.rol!r})"
