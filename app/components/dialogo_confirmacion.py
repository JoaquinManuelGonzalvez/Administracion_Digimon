"""Diálogo de confirmación reutilizable: «¿Seguro que…?» con Cancelar y una acción."""

from collections.abc import Callable

import flet as ft


class DialogoConfirmacion:
    """AlertDialog modal que pide confirmación antes de una acción que no se puede deshacer.

    Ejemplo de uso:

        DialogoConfirmacion(
            titulo="Borrar Digimon",
            mensaje="¿Seguro que quieres borrar «Agumon»? Esta acción no se puede deshacer.",
            texto_confirmar="Borrar",
            al_confirmar=funcion_sin_argumentos,
        ).abrir(page)

    - Cancelar: solo cierra el diálogo.
    - Botón de confirmar: cierra el diálogo y después llama a al_confirmar.

    Es modal: no se cierra al pulsar fuera, hay que elegir uno de los dos botones.
    No sabe nada de Digimon ni de la base de datos, así que sirve para cualquier pantalla.
    """

    def __init__(
        self,
        titulo: str,
        mensaje: str,
        texto_confirmar: str,
        al_confirmar: Callable[[], None],
    ):
        self.al_confirmar = al_confirmar
        self.dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(titulo),
            content=ft.Text(mensaje),
            actions=[
                ft.TextButton("Cancelar", on_click=self._cancelar),
                ft.Button(
                    content=texto_confirmar,
                    bgcolor=ft.Colors.ERROR,  # rojo: avisa de que es una acción peligrosa
                    color=ft.Colors.ON_ERROR,
                    on_click=self._confirmar,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def abrir(self, page: ft.Page) -> None:
        """Muestra el diálogo."""
        page.show_dialog(self.dialogo)

    def _cancelar(self, e: ft.Event[ft.TextButton]) -> None:
        """Cierra el diálogo sin hacer nada más."""
        e.control.page.pop_dialog()

    def _confirmar(self, e: ft.Event[ft.Button]) -> None:
        """Cierra el diálogo y ejecuta la acción confirmada."""
        e.control.page.pop_dialog()
        self.al_confirmar()
