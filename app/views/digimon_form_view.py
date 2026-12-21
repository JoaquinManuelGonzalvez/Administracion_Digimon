"""Formulario de Digimon dentro de un AlertDialog: sirve para crear y para editar."""

from collections.abc import Callable

import flet as ft

from app.repositories import catalogo_repository
from app.repositories.digimon_repository import LONGITUD_MAXIMA_NOMBRE, NombreRepetidoError
from app.schemas import CatalogoDTO, DigimonDTO
from app.services import digimon_service, sesion

ANCHO = 400


class DigimonFormView:
    """Formulario de alta y edición de un Digimon.

    - DigimonFormView(al_guardar=...)            -> formulario vacío para crear.
    - DigimonFormView(al_guardar=..., digimon=d) -> formulario relleno para editar d.

    al_guardar es una función sin argumentos que se llama después de guardar
    correctamente; la lista la usa para refrescar la tabla.
    """

    def __init__(self, al_guardar: Callable[[], None], digimon: DigimonDTO | None = None):
        self.al_guardar = al_guardar
        self.digimon = digimon  # None = crear; un DigimonDTO = editar

        # Campos de texto: el error se muestra con la propiedad error.
        self.nombre = ft.TextField(
            label="Nombre *",
            max_length=LONGITUD_MAXIMA_NOMBRE,
            value=digimon.nombre if digimon else "",
            autofocus=True,
        )
        self.descripcion = ft.TextField(
            label="Descripción",
            multiline=True,
            min_lines=2,
            max_lines=4,
            value=(digimon.descripcion or "") if digimon else "",
        )

        # Desplegables: el error se muestra con la propiedad error_text.
        self.etapa = ft.Dropdown(
            label="Etapa *",
            width=ANCHO,
            options=self._opciones(catalogo_repository.listar_etapas()),
            value=str(digimon.etapa_id) if digimon else None,
        )
        self.atributo = ft.Dropdown(
            label="Atributo *",
            width=ANCHO,
            options=self._opciones(catalogo_repository.listar_atributos()),
            value=str(digimon.atributo_id) if digimon else None,
        )
        self.tipo = ft.Dropdown(
            label="Tipo *",
            width=ANCHO,
            options=self._opciones(catalogo_repository.listar_tipos()),
            value=str(digimon.tipo_id) if digimon else None,
        )

        # Errores que no son de un campo concreto (por ejemplo, un catálogo borrado).
        self.error_general = ft.Text(color=ft.Colors.ERROR, visible=False)

        self.dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Digimon" if digimon else "Nuevo Digimon"),
            content=ft.Column(
                controls=[
                    self.nombre,
                    self.descripcion,
                    self.etapa,
                    self.atributo,
                    self.tipo,
                    self.error_general,
                ],
                tight=True,
                width=ANCHO,
                scroll=ft.ScrollMode.AUTO,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=self._cancelar),
                ft.Button(content="Guardar", on_click=self._guardar),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def abrir(self, page: ft.Page) -> None:
        """Muestra el formulario como diálogo."""
        page.show_dialog(self.dialogo)

    # ----------------------------------------------------------------------
    # Botones
    # ----------------------------------------------------------------------

    def _cancelar(self, e: ft.Event[ft.TextButton]) -> None:
        """Cierra el diálogo sin guardar."""
        e.control.page.pop_dialog()

    def _guardar(self, e: ft.Event[ft.Button]) -> None:
        """Valida, guarda con el repositorio y, si todo va bien, cierra y avisa a la lista."""
        page = e.control.page
        if self._validar():
            try:
                self._enviar_al_repositorio()
            except NombreRepetidoError as error:
                self.nombre.error = str(error)
            except (ValueError, sesion.PermisoDenegadoError) as error:
                self.error_general.value = str(error)
                self.error_general.visible = True
            else:
                page.pop_dialog()
                self.al_guardar()
                return
        page.update()  # muestra los mensajes de error en el diálogo

    # ----------------------------------------------------------------------
    # Funciones internas
    # ----------------------------------------------------------------------

    def _validar(self) -> bool:
        """Comprueba los campos y escribe los errores debajo de cada uno."""
        self._limpiar_errores()
        valido = True

        nombre = (self.nombre.value or "").strip()
        if not nombre:
            self.nombre.error = "El nombre es obligatorio."
            valido = False
        elif len(nombre) > LONGITUD_MAXIMA_NOMBRE:
            self.nombre.error = f"Máximo {LONGITUD_MAXIMA_NOMBRE} caracteres."
            valido = False

        if not self.etapa.value:
            self.etapa.error_text = "Elige una etapa."
            valido = False
        if not self.atributo.value:
            self.atributo.error_text = "Elige un atributo."
            valido = False
        if not self.tipo.value:
            self.tipo.error_text = "Elige un tipo."
            valido = False

        return valido

    def _limpiar_errores(self) -> None:
        """Borra los mensajes de error de un intento anterior."""
        self.nombre.error = None
        self.etapa.error_text = None
        self.atributo.error_text = None
        self.tipo.error_text = None
        self.error_general.visible = False

    def _enviar_al_repositorio(self) -> None:
        """Llama a crear() o a actualizar() de digimon_service (que comprueba el permiso)."""
        datos = {
            "etapa_id": int(self.etapa.value),
            "atributo_id": int(self.atributo.value),
            "tipo_id": int(self.tipo.value),
            "descripcion": (self.descripcion.value or "").strip() or None,
        }
        if self.digimon is None:
            digimon_service.crear(self.nombre.value, **datos)
        elif digimon_service.actualizar(self.digimon.id, self.nombre.value, **datos) is None:
            raise ValueError("Este Digimon ya no existe: puede que se haya borrado.")

    @staticmethod
    def _opciones(catalogo: list[CatalogoDTO]) -> list[ft.DropdownOption]:
        """Convierte un catálogo en opciones de desplegable (la clave es el id como texto)."""
        return [ft.DropdownOption(key=str(item.id), text=item.nombre) for item in catalogo]
