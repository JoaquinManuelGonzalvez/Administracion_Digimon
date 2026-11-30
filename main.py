import flet as ft

def main(page: ft.Page):
    page.title = "Administración Digimon"
    page.padding = 20

    page.add(
        ft.Text("¡Hola mundo!", size=40, weight=ft.FontWeight.BOLD),
    )

ft.run(main)