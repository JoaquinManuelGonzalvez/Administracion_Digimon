"""Pantalla de inicio de sesión: lo primero que se ve al abrir la aplicación."""

from collections.abc import Callable

import flet as ft

from app.services import auth_service

ANCHO = 320


class LoginView:
    """Usuario, contraseña, botón «Entrar» y enlace «Crear cuenta».

    - al_entrar: se llama sin argumentos cuando el login es correcto (la
      sesión ya está iniciada en app/services/sesion.py).
    - al_crear_cuenta: se llama al pulsar «Crear cuenta».
    """

    def __init__(
        self,
        al_entrar: Callable[[], None],
        al_crear_cuenta: Callable[[], None],
        nombre_inicial: str = "",
    ):
        self.al_entrar = al_entrar
        self.al_crear_cuenta = al_crear_cuenta
        self.nombre_inicial = nombre_inicial

    def construir(self) -> ft.Control:
        """Devuelve el formulario de login centrado en la ventana."""
        self.nombre = ft.TextField(
            label="Usuario",
            value=self.nombre_inicial,
            autofocus=True,
            width=ANCHO,
            on_submit=self._entrar,  # Intro
        )
        self.password = ft.TextField(
            label="Contraseña",
            password=True,              # oculta lo que se escribe
            can_reveal_password=True,   # icono para mostrarla
            width=ANCHO,
            on_submit=self._entrar,
        )
        # El error del login no es de un campo concreto: va en un texto aparte.
        self.error = ft.Text(color=ft.Colors.ERROR, visible=False)

        return ft.Container(
            alignment=ft.Alignment.CENTER,
            expand=True,
            content=ft.Column(
                controls=[
                    ft.Text("Administración Digimon", size=28, weight=ft.FontWeight.BOLD),
                    ft.Text("Inicia sesión para continuar"),
                    self.nombre,
                    self.password,
                    self.error,
                    ft.Button(content="Entrar", width=ANCHO, on_click=self._entrar),
                    ft.TextButton("¿No tienes cuenta? Crear cuenta", on_click=self._crear_cuenta),
                ],
                tight=True,
                spacing=15,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def _entrar(self, e) -> None:
        """Comprueba los datos con auth_service; si son correctos, pasa a la aplicación."""
        try:
            auth_service.iniciar_sesion(self.nombre.value, self.password.value)
        except auth_service.LoginError as error:
            self.error.value = str(error)
            self.error.visible = True
            self.password.value = ""  # se vacía la contraseña, no el usuario
            e.control.page.update()
            return
        self.al_entrar()

    def _crear_cuenta(self, e: ft.Event[ft.TextButton]) -> None:
        """Va a la pantalla de registro."""
        self.al_crear_cuenta()
