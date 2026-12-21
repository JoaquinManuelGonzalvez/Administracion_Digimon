"""Pantalla de registro: cualquier persona puede crear una cuenta de usuario normal."""

from collections.abc import Callable

import flet as ft

from app.services import auth_service

ANCHO = 320


class RegistroView:
    """Nombre, contraseña escrita dos veces y botones «Crear cuenta» y «Volver».

    - al_registrarse: se llama sin argumentos cuando la cuenta se ha creado (la
      sesión ya queda iniciada).
    - al_volver: vuelve al login.
    """

    def __init__(self, al_registrarse: Callable[[], None], al_volver: Callable[[], None]):
        self.al_registrarse = al_registrarse
        self.al_volver = al_volver

    def construir(self) -> ft.Control:
        """Devuelve el formulario de registro centrado en la ventana."""
        self.nombre = ft.TextField(label="Nombre de usuario", autofocus=True, width=ANCHO)
        self.password = ft.TextField(
            label=f"Contraseña (mínimo {auth_service.LONGITUD_MINIMA_PASSWORD} caracteres)",
            password=True,
            can_reveal_password=True,
            width=ANCHO,
        )
        self.repetida = ft.TextField(
            label="Repite la contraseña",
            password=True,
            can_reveal_password=True,
            width=ANCHO,
            on_submit=self._registrar,
        )
        self._campos = {"nombre": self.nombre, "password": self.password, "repetida": self.repetida}

        return ft.Container(
            alignment=ft.Alignment.CENTER,
            expand=True,
            content=ft.Column(
                controls=[
                    ft.Text("Crear cuenta", size=28, weight=ft.FontWeight.BOLD),
                    ft.Text("Las cuentas nuevas son de usuario normal."),
                    self.nombre,
                    self.password,
                    self.repetida,
                    ft.Button(content="Crear cuenta", width=ANCHO, on_click=self._registrar),
                    ft.TextButton("Volver al inicio de sesión", on_click=self._volver),
                ],
                tight=True,
                spacing=15,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def _registrar(self, e) -> None:
        """Crea la cuenta con auth_service; si un dato falla, lo muestra debajo de su campo."""
        for campo in self._campos.values():
            campo.error = None
        try:
            auth_service.registrar(self.nombre.value, self.password.value, self.repetida.value)
        except auth_service.DatosRegistroError as error:
            self._campos[error.campo].error = str(error)
            e.control.page.update()
            return
        self.al_registrarse()

    def _volver(self, e: ft.Event[ft.TextButton]) -> None:
        """Vuelve al login sin crear la cuenta."""
        self.al_volver()
