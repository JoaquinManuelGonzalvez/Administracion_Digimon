"""Pantalla de la sección Digimon: listado en una tabla."""

import flet as ft

from app.repositories import digimon_repository
from app.schemas import DigimonDTO

# Texto que se muestra cuando un Digimon no tiene etapa.
SIN_DATO = "—"

COLUMNAS = ("Nombre", "Etapa", "Atributo", "Tipo")


class DigimonListaView:
    """Listado de todos los Digimon en una tabla (DataTable).

    Solo usa el repositorio: no importa SQLAlchemy ni app/models.py.
    """

    def construir(self) -> ft.Control:
        """Devuelve los controles de la pantalla.

        Lee los Digimon cada vez que se llama, así que al volver a la sección
        se ven los datos actuales de la base de datos.
        """
        digimones = digimon_repository.listar_todos()

        if digimones:
            contenido = self._crear_tabla(digimones)
        else:
            contenido = ft.Text("Todavía no hay ningún Digimon.", italic=True)

        return ft.Column(
            controls=[
                ft.Text("Digimon", size=30, weight=ft.FontWeight.BOLD),
                ft.Text(f"{len(digimones)} Digimon en total"),
                contenido,
            ],
            scroll=ft.ScrollMode.AUTO,  # barra de desplazamiento si hay muchos
            expand=True,
        )

    def _crear_tabla(self, digimones: list[DigimonDTO]) -> ft.DataTable:
        """Crea la tabla con una columna por cada nombre de COLUMNAS y una fila por Digimon."""
        return ft.DataTable(
            columns=[ft.DataColumn(label=ft.Text(titulo)) for titulo in COLUMNAS],
            rows=[self._crear_fila(digimon) for digimon in digimones],
        )

    def _crear_fila(self, digimon: DigimonDTO) -> ft.DataRow:
        """Crea la fila de un Digimon; las celdas van en el mismo orden que COLUMNAS."""
        valores = [
            digimon.nombre,
            digimon.etapa or SIN_DATO,
            digimon.atributo,
            digimon.tipo,
        ]
        return ft.DataRow(cells=[ft.DataCell(ft.Text(valor)) for valor in valores])
