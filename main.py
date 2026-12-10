"""Punto de entrada: ventana con barra lateral de navegación y contenido."""

import flet as ft

from app.views.digimon_lista_view import DigimonListaView
from app.views.favoritos_view import FavoritosView
from app.views.usuarios_view import UsuariosView


def main(page: ft.Page):
    """Construye la ventana: barra lateral a la izquierda y contenido a la derecha."""
    page.title = "Administración Digimon"

    # Una pantalla por opción de la barra, en el MISMO orden que los destinos.
    pantallas = [DigimonListaView(), FavoritosView(), UsuariosView()]

    # Zona de la derecha. Al arrancar muestra la primera pantalla (índice 0).
    contenido = ft.Container(content=pantallas[0].construir(), expand=True, padding=20)

    def cambiar_seccion(e: ft.Event[ft.NavigationRail]):
        """Se ejecuta al pulsar una opción de la barra (evento on_change)."""
        indice = e.control.selected_index  # 0, 1 o 2 según la opción pulsada
        if indice is None:
            return
        contenido.content = pantallas[indice].construir()
        page.update()  # envía el cambio a la ventana

    barra = ft.NavigationRail(
        selected_index=0,  # opción marcada al arrancar
        label_type=ft.NavigationRailLabelType.ALL,
        on_change=cambiar_seccion,
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.PETS_OUTLINED, selected_icon=ft.Icons.PETS, label="Digimon"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.FAVORITE_BORDER, selected_icon=ft.Icons.FAVORITE, label="Favoritos"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.PEOPLE_OUTLINE, selected_icon=ft.Icons.PEOPLE, label="Usuarios"
            ),
        ],
    )

    page.add(
        ft.Row(
            controls=[barra, ft.VerticalDivider(width=1), contenido],
            expand=True,
        )
    )


if __name__ == "__main__":
    ft.run(main)
