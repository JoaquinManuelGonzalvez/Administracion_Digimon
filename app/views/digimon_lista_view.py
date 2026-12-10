"""Pantalla de la sección Digimon."""

import flet as ft


class DigimonListaView:
    """Listado de Digimon. De momento solo muestra su título."""

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla."""
        return ft.Column(
            controls=[ft.Text("Digimon", size=30, weight=ft.FontWeight.BOLD)],
        )
