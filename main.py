import typer
from typing_extensions import Annotated
from database import setup_database, CONSOLE
from crud import database_operation
import time
import os


def menu():
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        CONSOLE.print(
            "========================== Menu Principal ==========================",
            style="purple",
        )
        CONSOLE.print("""
1. Listar Información Tablas
2. Agregar Cliente/Producto
3. Registrar Venta
4. Actualizar Cliente/Producto
5. Eliminar Venta
0. Salir
""")
        menu_option = input("Elige una opción: ")
        if not menu_option.isdigit():
            CONSOLE.print("⚠️No Ingresó una opción", style="dark_orange")
            time.sleep(1)
            continue
        match int(menu_option):
            case 0:
                CONSOLE.print("👋Bye...", style="purple")
                exit(0)
            case 1:
                database_operation(1)
            case 2:
                database_operation(2)
            case 3:
                database_operation(3)
            case 4:
                database_operation(4)
            case 5:
                database_operation(5)
            case _:
                CONSOLE.print("❌Opción No Valida", style="red")


def main(
    setup: Annotated[
        bool,
        typer.Option(
            "--setup", help="initial setup: create database, tables, and dummy data"
        ),
    ] = False,
):
    if not setup:
        menu()
    else:
        setup_database()


if __name__ == "__main__":
    typer.run(main)

    991010
