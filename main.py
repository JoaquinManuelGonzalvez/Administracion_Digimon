"""Punto de entrada: muestra el login y, tras entrar, la ventana con la barra lateral."""

import flet as ft

from app.components.barra_navegacion import BarraNavegacion, Seccion
from app.services import auth_service, sesion
from app.views.digimon_lista_view import DigimonListaView
from app.views.favoritos_view import FavoritosView
from app.views.login_view import LoginView
from app.views.registro_view import RegistroView
from app.views.usuarios_view import UsuariosView

# Todas las secciones posibles. Usuarios solo la ven los administradores.
SECCIONES = [
    Seccion("Digimon", ft.Icons.PETS_OUTLINED, ft.Icons.PETS),
    Seccion("Favoritos", ft.Icons.FAVORITE_BORDER, ft.Icons.FAVORITE),
    Seccion("Usuarios", ft.Icons.PEOPLE_OUTLINE, ft.Icons.PEOPLE, solo_admin=True),
]

# Qué pantalla se construye para cada sección.
PANTALLAS = {
    "Digimon": DigimonListaView,
    "Favoritos": FavoritosView,
    "Usuarios": UsuariosView,
}


def main(page: ft.Page):
    """Configura la página y empieza por el login."""
    page.title = "Administración Digimon"

    def mostrar(control: ft.Control) -> None:
        """Sustituye todo lo que hay en la ventana por el control indicado."""
        page.controls.clear()
        page.add(control)

    def mostrar_login(nombre_inicial: str = "") -> None:
        mostrar(
            LoginView(
                al_entrar=mostrar_aplicacion,
                al_crear_cuenta=mostrar_registro,
                nombre_inicial=nombre_inicial,
            ).construir()
        )

    def mostrar_registro() -> None:
        mostrar(RegistroView(al_registrarse=mostrar_aplicacion, al_volver=mostrar_login).construir())

    def cerrar_sesion() -> None:
        auth_service.cerrar_sesion()
        mostrar_login()

    def mostrar_aplicacion() -> None:
        """Ventana principal: barra lateral según el rol y contenido de la sección elegida."""
        usuario = sesion.usuario_actual()
        contenido = ft.Container(expand=True, padding=20)

        def seleccionar(seccion: Seccion) -> None:
            contenido.content = PANTALLAS[seccion.titulo]().construir()
            page.update()

        barra = BarraNavegacion(
            secciones=SECCIONES,
            es_admin=usuario.es_admin,
            nombre_usuario=usuario.nombre_usuario,
            al_seleccionar=seleccionar,
            al_cerrar_sesion=cerrar_sesion,
        )
        contenido.content = PANTALLAS[barra.visibles[0].titulo]().construir()
        mostrar(
            ft.Row(
                controls=[barra.construir(), ft.VerticalDivider(width=1), contenido],
                expand=True,
            )
        )

    mostrar_login()


if __name__ == "__main__":
    ft.run(main)
