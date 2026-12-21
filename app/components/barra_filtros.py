"""Barra de búsqueda y filtros del listado de Digimon.

Solo recoge lo que escribe y elige el usuario: no construye consultas ni filtra
nada. Quien la usa (la vista) lee valores() y se los pasa al repositorio.
"""

from collections.abc import Callable

import flet as ft

from app.repositories import catalogo_repository
from app.schemas import CatalogoDTO

TODAS = "todas"  # clave de la opción «Todas» de los desplegables (= sin filtro)
ANCHO_DESPLEGABLE = 170


class BarraFiltros:
    """Campo de texto, desplegables de etapa, atributo y tipo y botones Buscar y Limpiar.

    al_buscar es una función sin argumentos que se llama al pulsar Intro en el
    campo de texto, «Buscar» o «Limpiar». La vista la usa para volver a cargar
    la tabla con los valores actuales de la barra.
    """

    def __init__(self, al_buscar: Callable[[], None]):
        self.al_buscar = al_buscar

        self.texto = ft.TextField(
            label="Buscar por nombre",
            prefix_icon=ft.Icons.SEARCH,
            width=240,
            on_submit=self._buscar,  # Intro en el campo
        )
        # Sin eventos: el valor se lee al buscar.
        self.etapa = self._desplegable("Etapa", catalogo_repository.listar_etapas())
        self.atributo = self._desplegable("Atributo", catalogo_repository.listar_atributos())
        self.tipo = self._desplegable("Tipo", catalogo_repository.listar_tipos())

    def construir(self) -> ft.Control:
        """Devuelve los controles de la barra (pasan a la línea siguiente si no caben)."""
        return ft.Row(
            controls=[
                self.texto,
                self.etapa,
                self.atributo,
                self.tipo,
                ft.Button(content="Buscar", icon=ft.Icons.SEARCH, on_click=self._buscar),
                ft.TextButton("Limpiar", on_click=self._limpiar),
            ],
            wrap=True,
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def valores(self) -> dict:
        """Devuelve los filtros listos para digimon_repository.buscar(**valores).

        Un desplegable en «Todas» se devuelve como None, es decir, «sin filtro».
        """
        return {
            "texto": self.texto.value or "",
            "etapa_id": self._id_elegido(self.etapa),
            "atributo_id": self._id_elegido(self.atributo),
            "tipo_id": self._id_elegido(self.tipo),
        }

    def hay_filtros(self) -> bool:
        """True si hay texto o algún desplegable distinto de «Todas»."""
        valores = self.valores()
        return bool(valores["texto"].strip()) or any(
            valores[clave] is not None for clave in ("etapa_id", "atributo_id", "tipo_id")
        )

    # ----------------------------------------------------------------------
    # Botones
    # ----------------------------------------------------------------------

    def _buscar(self, e) -> None:
        """Avisa a la vista de que hay que buscar con los valores actuales."""
        self.al_buscar()

    def _limpiar(self, e: ft.Event[ft.TextButton]) -> None:
        """Vacía el texto, pone los desplegables en «Todas» y vuelve a buscar."""
        self.texto.value = ""
        for desplegable in (self.etapa, self.atributo, self.tipo):
            desplegable.value = TODAS
        self.al_buscar()

    # ----------------------------------------------------------------------
    # Funciones internas
    # ----------------------------------------------------------------------

    @staticmethod
    def _desplegable(etiqueta: str, catalogo: list[CatalogoDTO]) -> ft.Dropdown:
        """Crea un desplegable con «Todas» seguido de los elementos del catálogo."""
        return ft.Dropdown(
            label=etiqueta,
            width=ANCHO_DESPLEGABLE,
            value=TODAS,
            options=[
                ft.DropdownOption(key=TODAS, text="Todas"),
                *[ft.DropdownOption(key=str(item.id), text=item.nombre) for item in catalogo],
            ],
        )

    @staticmethod
    def _id_elegido(desplegable: ft.Dropdown) -> int | None:
        """Convierte el valor del desplegable en un id, o None si es «Todas»."""
        if not desplegable.value or desplegable.value == TODAS:
            return None
        return int(desplegable.value)
