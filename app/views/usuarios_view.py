"""Pantalla de la sección Usuarios (solo administradores): lista de usuarios y cambio de rol."""

import flet as ft

from app.schemas import UsuarioDTO
from app.services import sesion, usuario_service


class UsuariosView:
    """Tabla con el nombre y el rol de cada usuario, y un botón para cambiar el rol.

    Usa usuario_service, que vuelve a comprobar que quien lo pide es
    administrador y aplica las reglas (último administrador, rol propio).
    """

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla, con los usuarios actuales."""
        self.zona_tabla = ft.Container()
        self._cargar_datos()
        self.columna = ft.Column(
            controls=[
                ft.Text("Usuarios", size=30, weight=ft.FontWeight.BOLD),
                ft.Text("Solo los administradores pueden ver esta pantalla y cambiar roles."),
                self.zona_tabla,
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        return self.columna

    def _cargar_datos(self) -> None:
        """Pide los usuarios al servicio y rellena la tabla."""
        try:
            usuarios = usuario_service.listar_usuarios()
        except sesion.PermisoDenegadoError as error:
            self.zona_tabla.content = ft.Text(str(error), color=ft.Colors.ERROR)
            return

        self.zona_tabla.content = ft.DataTable(
            columns=[
                ft.DataColumn(label=ft.Text("Usuario")),
                ft.DataColumn(label=ft.Text("Rol")),
                ft.DataColumn(label=ft.Text("Acciones")),
            ],
            rows=[self._crear_fila(usuario) for usuario in usuarios],
        )

    def _crear_fila(self, usuario: UsuarioDTO) -> ft.DataRow:
        """Fila de un usuario; el usuario conectado aparece marcado con «(tú)»."""
        es_yo = usuario.id == sesion.usuario_actual().id
        nombre = f"{usuario.nombre_usuario} (tú)" if es_yo else usuario.nombre_usuario
        boton = ft.OutlinedButton(
            content="Quitar administrador" if usuario.es_admin else "Hacer administrador",
            data=usuario,  # así _cambiar_rol sabe a quién se refiere
            on_click=self._cambiar_rol,
        )
        return ft.DataRow(
            cells=[
                ft.DataCell(ft.Text(nombre)),
                ft.DataCell(ft.Text("Administrador" if usuario.es_admin else "Usuario")),
                ft.DataCell(boton),
            ]
        )

    def _cambiar_rol(self, e: ft.Event[ft.OutlinedButton]) -> None:
        """Cambia el rol del usuario de la fila y avisa con un SnackBar."""
        page = e.control.page  # se guarda antes de redibujar la tabla
        usuario: UsuarioDTO = e.control.data
        nuevo_rol = "usuario" if usuario.es_admin else "admin"
        try:
            actualizado = usuario_service.cambiar_rol(usuario.id, nuevo_rol)
            if actualizado is None:
                mensaje = f"«{usuario.nombre_usuario}» ya no existe."
            elif actualizado.es_admin:
                mensaje = f"«{actualizado.nombre_usuario}» ahora es administrador."
            else:
                mensaje = f"«{actualizado.nombre_usuario}» ahora es usuario normal."
        except (ValueError, sesion.PermisoDenegadoError) as error:
            mensaje = str(error)

        self._cargar_datos()
        self.columna.update()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))
