"""Pantalla de la sección Favoritos: los Digimon que ha marcado el usuario conectado."""

import flet as ft

from app.schemas import DigimonDTO
from app.services import favorito_service, sesion

COLUMNAS = ("Nombre", "Etapa", "Atributo", "Tipo", "Quitar")


class FavoritosView:
    """Tabla con los favoritos del usuario conectado y un botón para quitar cada uno.

    Usa favorito_service, que toma el usuario de la sesión.
    """

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla, con los favoritos actuales."""
        self.contador = ft.Text()
        self.zona_tabla = ft.Container()
        self._cargar_datos()
        self.columna = ft.Column(
            controls=[
                ft.Text("Mis favoritos", size=30, weight=ft.FontWeight.BOLD),
                self.contador,
                self.zona_tabla,
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        return self.columna

    def _cargar_datos(self) -> None:
        """Pide los favoritos al servicio y rellena el contador y la tabla."""
        try:
            favoritos = favorito_service.mis_favoritos()
        except sesion.PermisoDenegadoError as error:
            self.contador.value = ""
            self.zona_tabla.content = ft.Text(str(error), color=ft.Colors.ERROR)
            return

        self.contador.value = f"{len(favoritos)} Digimon en tus favoritos"
        if not favoritos:
            self.zona_tabla.content = ft.Text(
                "Todavía no tienes favoritos. Márcalos con el corazón en la sección Digimon.",
                italic=True,
            )
            return
        self.zona_tabla.content = ft.DataTable(
            columns=[ft.DataColumn(label=ft.Text(titulo)) for titulo in COLUMNAS],
            rows=[self._crear_fila(digimon) for digimon in favoritos],
        )

    def _crear_fila(self, digimon: DigimonDTO) -> ft.DataRow:
        """Fila de un favorito; las celdas van en el mismo orden que COLUMNAS."""
        quitar = ft.IconButton(
            icon=ft.Icons.FAVORITE,
            icon_color=ft.Colors.RED,
            tooltip=f"Quitar {digimon.nombre} de favoritos",
            data=digimon,
            on_click=self._quitar,
        )
        valores = [digimon.nombre, digimon.etapa, digimon.atributo, digimon.tipo]
        return ft.DataRow(
            cells=[ft.DataCell(ft.Text(valor)) for valor in valores] + [ft.DataCell(quitar)]
        )

    def _quitar(self, e: ft.Event[ft.IconButton]) -> None:
        """Quita el Digimon de favoritos, redibuja la tabla y avisa."""
        page = e.control.page  # se guarda antes de redibujar la tabla
        digimon: DigimonDTO = e.control.data
        try:
            favorito_service.alternar(digimon.id)
            mensaje = f"«{digimon.nombre}» quitado de favoritos"
        except (ValueError, sesion.PermisoDenegadoError) as error:
            mensaje = str(error)

        self._cargar_datos()
        self.columna.update()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))
