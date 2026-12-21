"""Controles de paginación: «Anterior», «Siguiente» y el texto de la página actual.

Es un componente genérico: no sabe nada de Digimon ni de la base de datos.
Muestra los números que le pasa la vista y avisa cuando se pide otra página.
"""

from collections.abc import Callable

import flet as ft


class ControlesPaginacion:
    """Botones Anterior/Siguiente y un texto como «Página 2 de 4 · Mostrando 11–20 de 37».

    al_cambiar_pagina recibe el número de la página pedida; la vista la guarda
    y vuelve a consultar el repositorio.
    """

    def __init__(self, al_cambiar_pagina: Callable[[int], None]):
        self.al_cambiar_pagina = al_cambiar_pagina
        self.pagina = 1

        self.boton_anterior = ft.OutlinedButton(
            content="Anterior", icon=ft.Icons.CHEVRON_LEFT, on_click=self._anterior
        )
        self.boton_siguiente = ft.OutlinedButton(
            content="Siguiente", icon=ft.Icons.CHEVRON_RIGHT, on_click=self._siguiente
        )
        self.texto = ft.Text()

    def construir(self) -> ft.Control:
        """Devuelve la fila con los botones y el texto, centrada."""
        return ft.Row(
            controls=[self.boton_anterior, self.texto, self.boton_siguiente],
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20,
        )

    def actualizar(self, pagina: int, total_paginas: int, desde: int, hasta: int, total: int) -> None:
        """Pone el texto y activa o desactiva los botones según la página actual."""
        self.pagina = pagina
        if total == 0:
            self.texto.value = "Sin resultados"
        else:
            self.texto.value = (
                f"Página {pagina} de {total_paginas} · Mostrando {desde}–{hasta} de {total}"
            )
        self.boton_anterior.disabled = pagina <= 1
        self.boton_siguiente.disabled = pagina >= total_paginas

    def _anterior(self, e: ft.Event[ft.OutlinedButton]) -> None:
        """Pide la página anterior."""
        self.al_cambiar_pagina(self.pagina - 1)

    def _siguiente(self, e: ft.Event[ft.OutlinedButton]) -> None:
        """Pide la página siguiente."""
        self.al_cambiar_pagina(self.pagina + 1)
