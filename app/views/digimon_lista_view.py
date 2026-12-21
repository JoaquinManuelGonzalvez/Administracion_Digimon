"""Pantalla de la sección Digimon: búsqueda, filtros y listado, con alta, edición y borrado."""

import flet as ft

from app.components.barra_filtros import BarraFiltros
from app.components.dialogo_confirmacion import DialogoConfirmacion
from app.repositories import digimon_repository
from app.schemas import DigimonDTO
from app.services import datos_iniciales
from app.views.digimon_form_view import DigimonFormView

COLUMNAS = ("Nombre", "Etapa", "Atributo", "Tipo", "Acciones")


class DigimonListaView:
    """Listado de Digimon en una tabla (DataTable), con barra de búsqueda y filtros.

    Solo usa repositorios y servicios: no importa SQLAlchemy ni app/models.py,
    y no filtra nada en Python: los filtros los aplica la consulta del repositorio.
    """

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla.

        Lee los Digimon cada vez que se llama, así que al volver a la sección
        se ven los datos actuales de la base de datos.
        """
        self.barra = BarraFiltros(al_buscar=self._refrescar)
        self.contador = ft.Text()
        self.zona_tabla = ft.Container()
        self._cargar_datos()

        self.columna = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Digimon", size=30, weight=ft.FontWeight.BOLD),
                        ft.Row(
                            controls=[
                                ft.OutlinedButton(
                                    content="Cargar datos de ejemplo",
                                    icon=ft.Icons.PLAYLIST_ADD,
                                    on_click=self._cargar_ejemplo,
                                ),
                                ft.Button(
                                    content="Nuevo Digimon",
                                    icon=ft.Icons.ADD,
                                    on_click=self._nuevo,
                                ),
                            ],
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                self.barra.construir(),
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

    def _cargar_ejemplo(self, e: ft.Event[ft.OutlinedButton]) -> None:
        """Carga los catálogos y Digimon de ejemplo que falten y avisa de cuántos."""
        page = e.control.page
        try:
            mensaje = datos_iniciales.cargar_datos_iniciales().resumen()
        except ValueError as error:
            mensaje = str(error)

        self._refrescar()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))

    def _pedir_borrado(self, e: ft.Event[ft.IconButton]) -> None:
        """Pide confirmación antes de borrar el Digimon de la fila pulsada."""
        page = e.control.page  # se guarda ahora: el botón desaparecerá al refrescar
        digimon: DigimonDTO = e.control.data
        DialogoConfirmacion(
            titulo="Borrar Digimon",
            mensaje=(
                f"¿Seguro que quieres borrar «{digimon.nombre}»? "
                "Esta acción no se puede deshacer."
            ),
            texto_confirmar="Borrar",
            al_confirmar=lambda: self._borrar(page, digimon),
        ).abrir(page)

    def _borrar(self, page: ft.Page, digimon: DigimonDTO) -> None:
        """Borra el Digimon (ya confirmado), refresca la tabla y muestra un aviso."""
        try:
            if digimon_repository.borrar(digimon.id):
                mensaje = f"«{digimon.nombre}» borrado"
            else:
                mensaje = f"«{digimon.nombre}» ya no existía"
        except ValueError as error:
            mensaje = str(error)

        self._refrescar()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))

    # ----------------------------------------------------------------------
    # Funciones internas
    # ----------------------------------------------------------------------

    def _refrescar(self) -> None:
        """Vuelve a buscar con los filtros actuales y redibuja la pantalla.

        Se usa al pulsar Buscar o Limpiar y después de crear, editar o borrar,
        así que los filtros se mantienen tras cada cambio.
        """
        self._cargar_datos()
        self.columna.update()

    def _cargar_datos(self) -> None:
        """Pide al repositorio los Digimon que cumplen los filtros y rellena la tabla."""
        digimones = digimon_repository.buscar(**self.barra.valores())
        hay_filtros = self.barra.hay_filtros()

        if hay_filtros:
            self.contador.value = f"{len(digimones)} Digimon encontrados"
        else:
            self.contador.value = f"{len(digimones)} Digimon en total"

        if digimones:
            self.zona_tabla.content = self._crear_tabla(digimones)
        elif hay_filtros:
            self.zona_tabla.content = ft.Text("Ningún Digimon coincide con los filtros.", italic=True)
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
        boton_borrar = ft.IconButton(
            icon=ft.Icons.DELETE,
            icon_color=ft.Colors.ERROR,
            tooltip=f"Borrar {digimon.nombre}",
            data=digimon,
            on_click=self._pedir_borrado,
        )
        acciones = ft.Row(controls=[boton_editar, boton_borrar], spacing=0, tight=True)
        return ft.DataRow(
            cells=[ft.DataCell(ft.Text(valor)) for valor in valores]
            + [ft.DataCell(acciones)]
        )
