"""Pantalla de la sección Digimon: listado en una tabla, con alta y edición."""

import flet as ft

from app.repositories import digimon_repository
from app.schemas import DigimonDTO
from app.views.digimon_form_view import DigimonFormView

COLUMNAS = ("Nombre", "Etapa", "Atributo", "Tipo", "Acciones")


class DigimonListaView:
    """Listado de todos los Digimon en una tabla (DataTable).

    Solo usa el repositorio: no importa SQLAlchemy ni app/models.py.
    """

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla.

        Lee los Digimon cada vez que se llama, así que al volver a la sección
        se ven los datos actuales de la base de datos.
        """
        self.contador = ft.Text()
        self.zona_tabla = ft.Container()
        self._cargar_datos()

        self.columna = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Digimon", size=30, weight=ft.FontWeight.BOLD),
                        ft.Button(
                            content="Nuevo Digimon",
                            icon=ft.Icons.ADD,
                            on_click=self._nuevo,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                self.contador,
                self.zona_tabla,
            ],
            scroll=ft.ScrollMode.AUTO,  # barra de desplazamiento si hay muchos
            expand=True,
        )
        return self.columna

    # ----------------------------------------------------------------------
    # Botones
    # ----------------------------------------------------------------------

    def _nuevo(self, e: ft.Event[ft.Button]) -> None:
        """Abre el formulario vacío para crear un Digimon."""
        DigimonFormView(al_guardar=self._refrescar).abrir(e.control.page)

    def _editar(self, e: ft.Event[ft.IconButton]) -> None:
        """Abre el formulario relleno con el Digimon de la fila pulsada."""
        digimon: DigimonDTO = e.control.data  # se guardó al crear el botón
        DigimonFormView(al_guardar=self._refrescar, digimon=digimon).abrir(e.control.page)

    # ----------------------------------------------------------------------
    # Funciones internas
    # ----------------------------------------------------------------------

    def _refrescar(self) -> None:
        """Vuelve a leer los Digimon y redibuja la tabla (tras crear o editar)."""
        self._cargar_datos()
        self.columna.update()

    def _cargar_datos(self) -> None:
        """Lee los Digimon del repositorio y rellena el contador y la tabla."""
        digimones = digimon_repository.listar_todos()
        self.contador.value = f"{len(digimones)} Digimon en total"
        if digimones:
            self.zona_tabla.content = self._crear_tabla(digimones)
        else:
            self.zona_tabla.content = ft.Text("Todavía no hay ningún Digimon.", italic=True)

    def _crear_tabla(self, digimones: list[DigimonDTO]) -> ft.DataTable:
        """Crea la tabla con una columna por cada nombre de COLUMNAS y una fila por Digimon."""
        return ft.DataTable(
            columns=[ft.DataColumn(label=ft.Text(titulo)) for titulo in COLUMNAS],
            rows=[self._crear_fila(digimon) for digimon in digimones],
        )

    def _crear_fila(self, digimon: DigimonDTO) -> ft.DataRow:
        """Crea la fila de un Digimon; las celdas van en el mismo orden que COLUMNAS."""
        valores = [
            digimon.nombre,
            digimon.etapa,
            digimon.atributo,
            digimon.tipo,
        ]
        boton_editar = ft.IconButton(
            icon=ft.Icons.EDIT,
            tooltip=f"Editar {digimon.nombre}",
            data=digimon,  # así _editar sabe qué Digimon editar
            on_click=self._editar,
        )
        return ft.DataRow(
            cells=[ft.DataCell(ft.Text(valor)) for valor in valores]
            + [ft.DataCell(boton_editar)]
        )
