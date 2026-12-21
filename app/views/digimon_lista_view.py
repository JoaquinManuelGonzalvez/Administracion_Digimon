"""Pantalla de la sección Digimon: búsqueda, filtros, orden y paginación, con alta, edición y borrado."""

import flet as ft

from app.components.barra_filtros import BarraFiltros
from app.components.dialogo_confirmacion import DialogoConfirmacion
from app.components.tabla_paginada import ControlesPaginacion
from app.repositories import digimon_repository
from app.schemas import DigimonDTO
from app.services import digimon_service, favorito_service, sesion
from app.views.digimon_form_view import DigimonFormView

# (título de la columna, clave de orden para el repositorio o None si no se ordena)
COLUMNAS = (
    ("Nombre", "nombre"),
    ("Etapa", "etapa"),
    ("Atributo", "atributo"),
    ("Tipo", "tipo"),
    ("Favorito", None),
    ("Acciones", None),
)


class DigimonListaView:
    """Listado de Digimon en una tabla (DataTable), con búsqueda, filtros, orden y paginación.

    Solo usa repositorios y servicios: no importa SQLAlchemy ni app/models.py.
    No filtra, ordena ni pagina nada en Python: lo hace la consulta del
    repositorio. La vista solo guarda qué página, columna y sentido hay elegidos.

    Para LEER usa digimon_repository; para ESCRIBIR, digimon_service, que
    vuelve a comprobar que el usuario es administrador. Los usuarios normales
    no ven los botones de crear, cargar datos, editar ni borrar.
    """

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla.

        Lee los Digimon cada vez que se llama, así que al volver a la sección
        se ven los datos actuales de la base de datos.
        """
        # Solo los administradores ven los botones de escritura y la columna Acciones.
        self.es_admin = sesion.es_admin()
        self.columnas = COLUMNAS if self.es_admin else COLUMNAS[:-1]

        # Estado elegido por el usuario (por defecto: nombre ascendente, página 1).
        self.orden = "nombre"
        self.ascendente = True
        self.pagina = 1

        self.barra = BarraFiltros(al_buscar=self._nueva_busqueda)
        self.paginacion = ControlesPaginacion(al_cambiar_pagina=self._ir_a_pagina)
        self.zona_tabla = ft.Container()
        self._cargar_datos()

        self.columna = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Digimon", size=30, weight=ft.FontWeight.BOLD),
                        ft.Row(
                            controls=[
                                ft.OutlinedButton(
                                    content="Cargar datos de ejemplo",
                                    icon=ft.Icons.PLAYLIST_ADD,
                                    on_click=self._cargar_ejemplo,
                                ),
                                ft.Button(
                                    content="Nuevo Digimon",
                                    icon=ft.Icons.ADD,
                                    on_click=self._nuevo,
                                ),
                            ],
                            visible=self.es_admin,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                self.barra.construir(),
                self.zona_tabla,
                self.paginacion.construir(),
            ],
            scroll=ft.ScrollMode.AUTO,  # barra de desplazamiento si hay muchos
            expand=True,
        )
        return self.columna

    # ----------------------------------------------------------------------
    # Botones
    # ----------------------------------------------------------------------

    def _nuevo(self, e: ft.Event[ft.Button]) -> None:
        """Abre el formulario vacío para crear un Digimon."""
        DigimonFormView(al_guardar=self._refrescar).abrir(e.control.page)

    def _editar(self, e: ft.Event[ft.IconButton]) -> None:
        """Abre el formulario relleno con el Digimon de la fila pulsada."""
        digimon: DigimonDTO = e.control.data  # se guardó al crear el botón
        DigimonFormView(al_guardar=self._refrescar, digimon=digimon).abrir(e.control.page)

    def _cargar_ejemplo(self, e: ft.Event[ft.OutlinedButton]) -> None:
        """Carga los catálogos y Digimon de ejemplo que falten y avisa de cuántos."""
        page = e.control.page
        try:
            mensaje = digimon_service.cargar_datos_ejemplo().resumen()
        except (ValueError, sesion.PermisoDenegadoError) as error:
            mensaje = str(error)

        self._refrescar()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))

    def _alternar_favorito(self, e: ft.Event[ft.IconButton]) -> None:
        """Marca o desmarca el Digimon de la fila como favorito del usuario conectado."""
        page = e.control.page  # se guarda antes de redibujar la tabla
        digimon: DigimonDTO = e.control.data
        try:
            if favorito_service.alternar(digimon.id):
                mensaje = f"«{digimon.nombre}» añadido a favoritos"
            else:
                mensaje = f"«{digimon.nombre}» quitado de favoritos"
        except (ValueError, sesion.PermisoDenegadoError) as error:
            mensaje = str(error)

        self._refrescar()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))

    def _pedir_borrado(self, e: ft.Event[ft.IconButton]) -> None:
        """Pide confirmación antes de borrar el Digimon de la fila pulsada."""
        page = e.control.page  # se guarda ahora: el botón desaparecerá al refrescar
        digimon: DigimonDTO = e.control.data
        DialogoConfirmacion(
            titulo="Borrar Digimon",
            mensaje=(
                f"¿Seguro que quieres borrar «{digimon.nombre}»? "
                "Esta acción no se puede deshacer."
            ),
            texto_confirmar="Borrar",
            al_confirmar=lambda: self._borrar(page, digimon),
        ).abrir(page)

    def _borrar(self, page: ft.Page, digimon: DigimonDTO) -> None:
        """Borra el Digimon (ya confirmado), refresca la tabla y muestra un aviso."""
        try:
            if digimon_service.borrar(digimon.id):
                mensaje = f"«{digimon.nombre}» borrado"
            else:
                mensaje = f"«{digimon.nombre}» ya no existía"
        except (ValueError, sesion.PermisoDenegadoError) as error:
            mensaje = str(error)

        self._refrescar()
        page.show_dialog(ft.SnackBar(ft.Text(mensaje)))

    # ----------------------------------------------------------------------
    # Funciones internas
    # ----------------------------------------------------------------------

    def _nueva_busqueda(self) -> None:
        """Buscar o Limpiar: los resultados cambian, así que se vuelve a la página 1."""
        self.pagina = 1
        self._refrescar()

    def _ir_a_pagina(self, pagina: int) -> None:
        """Anterior o Siguiente: se pide otra página con los mismos filtros y orden."""
        self.pagina = pagina
        self._refrescar()

    def _ordenar(self, e: ft.DataColumnSortEvent) -> None:
        """Clic en una cabecera: Flet indica la columna y el sentido (asc. al primer clic)."""
        self.orden = self.columnas[e.column_index][1]
        self.ascendente = e.ascending
        self.pagina = 1
        self._refrescar()

    def _refrescar(self) -> None:
        """Vuelve a consultar con los filtros, orden y página actuales y redibuja.

        Después de crear, editar o borrar se mantienen filtros, orden y página.
        Si la página ya no existe (por ejemplo, al borrar el último Digimon de la
        última página), el repositorio devuelve la última que sí existe.
        """
        self._cargar_datos()
        self.columna.update()

    def _cargar_datos(self) -> None:
        """Pide al repositorio los Digimon que cumplen los filtros y rellena la tabla."""
        resultado = digimon_repository.buscar_pagina(
            **self.barra.valores(),
            orden=self.orden,
            ascendente=self.ascendente,
            pagina=self.pagina,
        )
        self.pagina = resultado.pagina  # por si el repositorio la ha corregido
        self.paginacion.actualizar(
            resultado.pagina,
            resultado.total_paginas,
            resultado.desde,
            resultado.hasta,
            resultado.total,
        )

        digimones = resultado.digimones
        hay_filtros = self.barra.hay_filtros()
        # Los favoritos del usuario en UNA consulta, para pintar el corazón de cada fila.
        try:
            self.favoritos = favorito_service.ids_mis_favoritos()
        except sesion.PermisoDenegadoError:
            self.favoritos = set()
        if digimones:
            self.zona_tabla.content = self._crear_tabla(digimones)
        elif hay_filtros:
            self.zona_tabla.content = ft.Text("Ningún Digimon coincide con los filtros.", italic=True)
        else:
            self.zona_tabla.content = ft.Text("Todavía no hay ningún Digimon.", italic=True)

    def _crear_tabla(self, digimones: list[DigimonDTO]) -> ft.DataTable:
        """Crea la tabla: cabeceras ordenables (menos Acciones) y una fila por Digimon.

        sort_column_index y sort_ascending hacen que Flet dibuje la flecha en la
        cabecera de la columna por la que se está ordenando.
        """
        claves = [clave for _, clave in self.columnas]
        return ft.DataTable(
            columns=[
                ft.DataColumn(
                    label=ft.Text(titulo),
                    on_sort=self._ordenar if clave else None,
                )
                for titulo, clave in self.columnas
            ],
            rows=[self._crear_fila(digimon) for digimon in digimones],
            sort_column_index=claves.index(self.orden),
            sort_ascending=self.ascendente,
        )

    def _crear_fila(self, digimon: DigimonDTO) -> ft.DataRow:
        """Crea la fila de un Digimon; las celdas van en el mismo orden que las columnas.

        La celda de Acciones (editar y borrar) solo se añade para administradores.
        """
        valores = [
            digimon.nombre,
            digimon.etapa,
            digimon.atributo,
            digimon.tipo,
        ]
        boton_editar = ft.IconButton(
            icon=ft.Icons.EDIT,
            tooltip=f"Editar {digimon.nombre}",
            data=digimon,  # así _editar sabe qué Digimon editar
            on_click=self._editar,
        )
        boton_borrar = ft.IconButton(
            icon=ft.Icons.DELETE,
            icon_color=ft.Colors.ERROR,
            tooltip=f"Borrar {digimon.nombre}",
            data=digimon,
            on_click=self._pedir_borrado,
        )
        acciones = ft.Row(controls=[boton_editar, boton_borrar], spacing=0, tight=True)
        es_favorito = digimon.id in self.favoritos
        boton_favorito = ft.IconButton(
            icon=ft.Icons.FAVORITE if es_favorito else ft.Icons.FAVORITE_BORDER,
            icon_color=ft.Colors.RED if es_favorito else None,
            tooltip="Quitar de favoritos" if es_favorito else "Añadir a favoritos",
            data=digimon,
            on_click=self._alternar_favorito,
        )
        celdas = [ft.DataCell(ft.Text(valor)) for valor in valores]
        celdas.append(ft.DataCell(boton_favorito))
        if self.es_admin:
            celdas.append(ft.DataCell(acciones))
        return ft.DataRow(cells=celdas)
