"""Barra lateral de navegación que muestra solo las secciones del rol del usuario."""

from collections.abc import Callable
from dataclasses import dataclass

import flet as ft


@dataclass(frozen=True)
class Seccion:
    """Una opción de la barra lateral."""

    titulo: str
    icono: str
    icono_seleccionado: str
    solo_admin: bool = False


class BarraNavegacion:
    """NavigationRail con las secciones permitidas, el usuario conectado y «Cerrar sesión».

    - secciones: todas las secciones posibles; se muestran solo las que el
      rol permite (las de solo_admin=True, únicamente a administradores).
    - al_seleccionar(seccion): se llama al pulsar una opción.
    - al_cerrar_sesion(): se llama al pulsar «Cerrar sesión».
    """

    def __init__(
        self,
        secciones: list[Seccion],
        es_admin: bool,
        nombre_usuario: str,
        al_seleccionar: Callable[[Seccion], None],
        al_cerrar_sesion: Callable[[], None],
    ):
        self.visibles = [s for s in secciones if es_admin or not s.solo_admin]
        self.es_admin = es_admin
        self.nombre_usuario = nombre_usuario
        self.al_seleccionar = al_seleccionar
        self.al_cerrar_sesion = al_cerrar_sesion

    def construir(self) -> ft.NavigationRail:
        """Devuelve la barra lateral, con la primera sección marcada."""
        return ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            on_change=self._cambiar,
            leading=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.ACCOUNT_CIRCLE),
                    ft.Text(self.nombre_usuario, weight=ft.FontWeight.BOLD),
                    ft.Text("Administrador" if self.es_admin else "Usuario", size=12),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
            ),
            destinations=[
                ft.NavigationRailDestination(
                    icon=s.icono, selected_icon=s.icono_seleccionado, label=s.titulo
                )
                for s in self.visibles
            ],
            trailing=ft.TextButton(
                "Cerrar sesión", icon=ft.Icons.LOGOUT, on_click=self._cerrar_sesion
            ),
        )

    def _cambiar(self, e: ft.Event[ft.NavigationRail]) -> None:
        """Avisa de qué sección se ha elegido."""
        indice = e.control.selected_index
        if indice is not None:
            self.al_seleccionar(self.visibles[indice])

    def _cerrar_sesion(self, e: ft.Event[ft.TextButton]) -> None:
        """Avisa de que el usuario quiere cerrar la sesión."""
        self.al_cerrar_sesion()
