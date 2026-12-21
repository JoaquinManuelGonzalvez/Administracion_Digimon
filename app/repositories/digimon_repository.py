"""Acceso a datos de los Digimon: CRUD, búsqueda, filtros, orden y paginación.

Es la única parte de la aplicación que consulta la tabla digimones. Devuelve
objetos DigimonDTO (app/schemas.py), nunca modelos de SQLAlchemy, para que las
vistas no dependan del ORM.

Cada función abre su propia sesión con SessionLocal() y la cierra al salir del
bloque with. Si algo falla antes del commit(), la sesión se cierra sin guardar
nada (equivale a un ROLLBACK).
"""

import math

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import SessionLocal
from app.models import Atributo, Digimon, Tipo, Usuario
from app.schemas import DigimonDTO, PaginaDigimon

LONGITUD_MAXIMA_NOMBRE = 50
TAMANO_PAGINA = 15

# Columnas por las que se puede ordenar el listado.
ORDENES = ("nombre", "etapa", "atributo", "tipo")


class NombreRepetidoError(ValueError):
    """Ya existe otro Digimon con ese nombre.

    Es un ValueError más concreto: así la interfaz puede mostrar este error
    debajo del campo nombre y el resto de errores en otro sitio.
    """

# Carga la etapa, el atributo y el tipo en la misma consulta (con JOIN), en
# lugar de lanzar un SELECT extra por cada Digimon al leer sus nombres.
_CARGAR_CATALOGOS = (
    joinedload(Digimon.etapa),
    joinedload(Digimon.atributo),
    joinedload(Digimon.tipo),
)


# --------------------------------------------------------------------------
# Lectura
# --------------------------------------------------------------------------

def buscar(
    texto: str | None = None,
    etapa_id: int | None = None,
    atributo_id: int | None = None,
    tipo_id: int | None = None,
    favoritos_de: int | None = None,
) -> list[DigimonDTO]:
    """Devuelve TODOS los Digimon que cumplen los filtros, ordenados por nombre (sin paginar).

    Cada filtro es opcional: si vale None (o el texto está vacío), esa condición
    no se añade a la consulta. Los que sí se indican se combinan con AND.
    Sin ningún filtro devuelve todos los Digimon, igual que listar_todos().
    favoritos_de: id de un usuario para quedarse solo con SUS favoritos.
    """
    consulta = select(Digimon).options(*_CARGAR_CATALOGOS)
    consulta = _filtrar(consulta, texto, etapa_id, atributo_id, tipo_id, favoritos_de)
    consulta = consulta.order_by(Digimon.nombre)

    with SessionLocal() as session:
        return [_a_dto(digimon) for digimon in session.scalars(consulta)]


def buscar_pagina(
    texto: str | None = None,
    etapa_id: int | None = None,
    atributo_id: int | None = None,
    tipo_id: int | None = None,
    favoritos_de: int | None = None,
    *,
    orden: str = "nombre",
    ascendente: bool = True,
    pagina: int = 1,
    tamano_pagina: int = TAMANO_PAGINA,
) -> PaginaDigimon:
    """Devuelve UNA página de los Digimon que cumplen los filtros, ya ordenada.

    - Filtros: los mismos que buscar(), opcionales y combinados con AND.
    - orden: "nombre", "etapa" (por orden de evolución), "atributo" o "tipo"
      (alfabéticamente). Los empates se deshacen por nombre.
    - pagina: empieza en 1. Si es mayor que la última, se devuelve la última.

    Hace dos consultas: una cuenta el total de resultados y otra trae solo los
    Digimon de la página (con LIMIT y OFFSET).

    Raises:
        ValueError: si el orden no existe o el tamaño de página es menor que 1.
    """
    if orden not in ORDENES:
        raise ValueError(f"Orden desconocido: {orden!r}. Usa uno de {ORDENES}.")
    if tamano_pagina < 1:
        raise ValueError("El tamaño de página debe ser 1 o más.")

    with SessionLocal() as session:
        # 1. ¿Cuántos resultados hay en total con estos filtros? (sin LIMIT)
        consulta_total = select(func.count()).select_from(Digimon)
        consulta_total = _filtrar(
            consulta_total, texto, etapa_id, atributo_id, tipo_id, favoritos_de
        )
        total = session.scalar(consulta_total)

        # 2. Página válida: entre 1 y la última (siempre hay al menos 1 página).
        total_paginas = max(1, math.ceil(total / tamano_pagina))
        pagina = min(max(pagina, 1), total_paginas)

        # 3. Solo los Digimon de esa página, en el orden pedido.
        consulta = select(Digimon).options(*_CARGAR_CATALOGOS)
        consulta = _filtrar(consulta, texto, etapa_id, atributo_id, tipo_id, favoritos_de)
        consulta = _ordenar(consulta, orden, ascendente)
        consulta = consulta.limit(tamano_pagina).offset((pagina - 1) * tamano_pagina)

        digimones = [_a_dto(digimon) for digimon in session.scalars(consulta)]

    return PaginaDigimon(
        digimones=digimones,
        total=total,
        pagina=pagina,
        tamano_pagina=tamano_pagina,
    )


def listar_todos() -> list[DigimonDTO]:
    """Devuelve todos los Digimon ordenados por nombre (buscar() sin filtros)."""
    return buscar()


def buscar_por_nombre(texto: str) -> list[DigimonDTO]:
    """Devuelve los Digimon cuyo nombre contiene el texto, sin distinguir mayúsculas."""
    return buscar(texto=texto)


def obtener_por_id(digimon_id: int) -> DigimonDTO | None:
    """Devuelve el Digimon con ese id, o None si no existe."""
    with SessionLocal() as session:
        digimon = session.get(Digimon, digimon_id, options=_CARGAR_CATALOGOS)
        return _a_dto(digimon) if digimon else None


# --------------------------------------------------------------------------
# Escritura
# --------------------------------------------------------------------------

def crear(
    nombre: str,
    *,
    etapa_id: int,
    atributo_id: int,
    tipo_id: int,
    descripcion: str | None = None,
) -> DigimonDTO:
    """Crea un Digimon y lo devuelve.

    Los parámetros después de nombre se pasan siempre por su nombre
    (etapa_id=..., atributo_id=..., tipo_id=...), para no confundir el orden de los id.

    Raises:
        NombreRepetidoError: si ya existe un Digimon con ese nombre (sin
            distinguir mayúsculas). Es un tipo de ValueError.
        ValueError: si el nombre está vacío o es demasiado largo, o si la
            etapa, el atributo o el tipo no existen.
    """
    nombre = _validar_nombre(nombre)
    with SessionLocal() as session:
        if _nombre_en_uso(session, nombre):
            raise NombreRepetidoError(f"Ya existe un Digimon llamado «{nombre}».")

        digimon = Digimon(
            nombre=nombre,
            descripcion=descripcion,
            etapa_id=etapa_id,
            atributo_id=atributo_id,
            tipo_id=tipo_id,
        )
        session.add(digimon)
        _confirmar(session)
        return _a_dto(digimon)


def actualizar(
    digimon_id: int,
    nombre: str,
    *,
    etapa_id: int,
    atributo_id: int,
    tipo_id: int,
    descripcion: str | None = None,
) -> DigimonDTO | None:
    """Sustituye todos los datos de un Digimon y lo devuelve actualizado.

    Devuelve None si no existe ningún Digimon con ese id.

    Raises:
        ValueError: en los mismos casos que crear(). Puede conservar su propio
            nombre, pero no usar el de otro Digimon.
    """
    nombre = _validar_nombre(nombre)
    with SessionLocal() as session:
        digimon = session.get(Digimon, digimon_id)
        if digimon is None:
            return None
        if _nombre_en_uso(session, nombre, excluir_id=digimon_id):
            raise NombreRepetidoError(f"Ya existe otro Digimon llamado «{nombre}».")

        digimon.nombre = nombre
        digimon.descripcion = descripcion
        digimon.etapa_id = etapa_id
        digimon.atributo_id = atributo_id
        digimon.tipo_id = tipo_id
        _confirmar(session)
        return _a_dto(digimon)


def borrar(digimon_id: int) -> bool:
    """Borra un Digimon (y sus filas en favoritos).

    Devuelve True si lo ha borrado y False si no existía.
    """
    with SessionLocal() as session:
        digimon = session.get(Digimon, digimon_id)
        if digimon is None:
            return False
        session.delete(digimon)
        _confirmar(session)
        return True


# --------------------------------------------------------------------------
# Funciones internas (el guion bajo indica que no se usan fuera de este archivo)
# --------------------------------------------------------------------------

def _filtrar(consulta, texto, etapa_id, atributo_id, tipo_id, favoritos_de=None):
    """Añade a la consulta un .where() por cada filtro con valor (se combinan con AND).

    Sirve tanto para la consulta que trae Digimon como para la que los cuenta.
    """
    texto = (texto or "").strip()
    if texto:
        consulta = consulta.where(Digimon.nombre.ilike(f"%{texto}%"))
    if etapa_id is not None:
        consulta = consulta.where(Digimon.etapa_id == etapa_id)
    if atributo_id is not None:
        consulta = consulta.where(Digimon.atributo_id == atributo_id)
    if tipo_id is not None:
        consulta = consulta.where(Digimon.tipo_id == tipo_id)
    if favoritos_de is not None:
        # .any() genera un EXISTS sobre la tabla favoritos: «existe una fila que
        # une este Digimon con este usuario». No duplica filas, al contrario que un JOIN.
        consulta = consulta.where(Digimon.usuarios_favorito.any(Usuario.id == favoritos_de))
    return consulta


def _ordenar(consulta, orden: str, ascendente: bool):
    """Añade el ORDER BY pedido y, si hace falta, el desempate por nombre.

    - "nombre": por el nombre del Digimon (es único, no necesita desempate).
    - "etapa": por etapa_id, que sigue el orden de evolución (Bebé, Novato...).
      Está en la propia tabla digimones, así que no hace falta JOIN.
    - "atributo" y "tipo": por el NOMBRE del atributo o del tipo, que está en
      otra tabla: hace falta un JOIN propio para poder usarlo en el ORDER BY.
    """
    if orden == "nombre":
        columna = Digimon.nombre
    elif orden == "etapa":
        columna = Digimon.etapa_id
    elif orden == "atributo":
        consulta = consulta.join(Digimon.atributo)
        columna = Atributo.nombre
    else:  # "tipo"
        consulta = consulta.join(Digimon.tipo)
        columna = Tipo.nombre

    columna = columna.asc() if ascendente else columna.desc()
    if orden == "nombre":
        return consulta.order_by(columna)
    # Desempate: entre Digimon con el mismo valor, siempre por nombre (que es único).
    return consulta.order_by(columna, Digimon.nombre)


def _validar_nombre(nombre: str) -> str:
    """Quita los espacios de los extremos y comprueba que el nombre es válido."""
    nombre = (nombre or "").strip()
    if not nombre:
        raise ValueError("El nombre del Digimon es obligatorio.")
    if len(nombre) > LONGITUD_MAXIMA_NOMBRE:
        raise ValueError(
            f"El nombre no puede tener más de {LONGITUD_MAXIMA_NOMBRE} caracteres."
        )
    return nombre


def _nombre_en_uso(session: Session, nombre: str, excluir_id: int | None = None) -> bool:
    """Comprueba si algún Digimon usa ya ese nombre, sin distinguir mayúsculas.

    Se compara en minúsculas para que SQLite y MariaDB se comporten igual:
    el UNIQUE de SQLite distingue mayúsculas y el de MariaDB normalmente no.
    """
    consulta = select(Digimon.id).where(func.lower(Digimon.nombre) == nombre.lower())
    if excluir_id is not None:
        consulta = consulta.where(Digimon.id != excluir_id)
    return session.scalar(consulta) is not None


def _confirmar(session: Session) -> None:
    """Hace commit(); si la base de datos rechaza el cambio, hace rollback().

    Raises:
        ValueError: si se incumple una restricción (por ejemplo, una etapa,
            atributo o tipo que no existe).
    """
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise ValueError(
            "No se pudo guardar el Digimon: comprueba que la etapa, "
            "el atributo y el tipo existen."
        ) from error


def _a_dto(digimon: Digimon) -> DigimonDTO:
    """Convierte un modelo de SQLAlchemy en un DigimonDTO (debe llamarse con la sesión abierta)."""
    return DigimonDTO(
        id=digimon.id,
        nombre=digimon.nombre,
        descripcion=digimon.descripcion,
        etapa_id=digimon.etapa_id,
        etapa=digimon.etapa.nombre,
        atributo_id=digimon.atributo_id,
        atributo=digimon.atributo.nombre,
        tipo_id=digimon.tipo_id,
        tipo=digimon.tipo.nombre,
    )
