"""Pantalla de la sección Usuarios."""

import flet as ft


class UsuariosView:
    """Gestión de usuarios (solo para administradores). De momento solo muestra su título."""

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla."""
        return ft.Column(
            controls=[ft.Text("Usuarios", size=30, weight=ft.FontWeight.BOLD)],
        )
