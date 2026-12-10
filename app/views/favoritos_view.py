"""Pantalla de la sección Favoritos."""

import flet as ft


class FavoritosView:
    """Favoritos del usuario. De momento solo muestra su título."""

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla."""
        return ft.Column(
            controls=[ft.Text("Favoritos", size=30, weight=ft.FontWeight.BOLD)],
        )
