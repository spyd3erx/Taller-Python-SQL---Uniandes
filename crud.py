from database import update_product_stock, get_connection, CONSOLE, DATABASE_NAME
import mysql.connector as mysqlc
from enum import Enum
import os
import time
from datetime import date
from rich.table import Table


class Tables(Enum):
    CLIENTES = "clientes"
    PRODUCTOS = "productos"
    VENTAS = "ventas"


def read_records(table_name: str) -> None:
    # crear el objeto, tabla para mostrar la información formateada
    table_data = Table(title=f"Mostrando la tabla {table_name}")
    with get_connection() as cnx:  # abrir una conexión
        cnx.database = DATABASE_NAME  # seleccionar la base de datos
        with cnx.cursor() as cursor:  # crear el cursor
            match (
                table_name
            ):  # seleccionar una de las tablas disponibles en la base de datos
                case Tables.CLIENTES.value:
                    cursor.execute("SELECT id, nombre, correo FROM clientes;")
                case Tables.PRODUCTOS.value:
                    cursor.execute("SELECT id, nombre, precio, stock FROM productos;")
                case Tables.VENTAS.value:
                    cursor.execute("""SELECT v.id, c.nombre as cliente, p.nombre as producto, v.cantidad, v.fecha_venta
                        FROM ventas v
                        JOIN clientes c ON v.cliente_id = c.id
                        JOIN productos p ON v.producto_id = p.id
                        WHERE is_active=1;""")

            # cargar dinamicamente los nombres de las columnas
            [table_data.add_column(c[0]) for c in cursor.description]

            # cargar dinamicamente las filas
            for row in cursor.fetchall():
                table_data.add_row(*[str(cell) for cell in row])

            # Mostrar la tabla
            CONSOLE.print(table_data)


def create_sale_record(cliente_id: int, product_id: int, quantity: int):
    try:
        with get_connection() as cnx:
            cnx.database = DATABASE_NAME
            with cnx.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO ventas(cliente_id, producto_id, cantidad, fecha_venta) VALUES(%s, %s, %s, %s)",
                    (cliente_id, product_id, quantity, date.today()),
                )
                stock_updated = update_product_stock(
                    cursor=cursor, product_id=product_id, purchased_products=quantity
                )
                if stock_updated:
                    cnx.commit()
                    CONSOLE.print("✅Venta registrada con exito!", style="green")
                    time.sleep(1)
                else:
                    cnx.rollback()  # opcional: deshacer si no hay stock
    except mysqlc.Error as err:
        CONSOLE.print(f"❌No se pudo registrar la venta: {err}", style="red")
        time.sleep(1)


def create_client():
    try:
        with get_connection() as cnx:
            cnx.database = DATABASE_NAME
            with cnx.cursor() as cursor:
                CONSOLE.print("Registrar Cliente", style="purple")
                nombre: str = input("Nombre: ").strip()
                while True:
                    correo: str = input("Correo: ").strip()
                    if "@" in correo and (
                        correo.endswith(".com") or correo.endswith(".co")
                    ):
                        cursor.execute(
                            "INSERT INTO clientes(nombre, correo) VALUES(%s, %s)",
                            (nombre, correo),
                        )
                        cnx.commit()
                        CONSOLE.print("✅Cliente Registrado con exito!", style="green")
                        break
                    else:
                        CONSOLE.print("❌Correo no valido", style="red")
    except mysqlc.Error as err:
        CONSOLE.print(f"❌No se pudó crear el cliente: {err}", style="red")


def create_product():
    try:
        with get_connection() as cnx:
            cnx.database = DATABASE_NAME
            with cnx.cursor() as cursor:
                CONSOLE.print("Registrar Producto", style="purple")
                nombre: str = input("Nombre del producto: ").strip()
                precio: float = float(input("Precio: "))
                stock: int = int(input("Stock inicial: "))
                cursor.execute(
                    "INSERT INTO productos(nombre, precio, stock) VALUES(%s, %s, %s)",
                    (nombre, precio, stock),
                )
                cnx.commit()
                CONSOLE.print("✅Producto registrado con éxito!", style="green")
    except mysqlc.Error as err:
        CONSOLE.print(f"❌No se pudo crear el producto: {err}", style="red")


def update_client():
    try:
        with get_connection() as cnx:
            cnx.database = DATABASE_NAME
            with cnx.cursor() as cursor:
                CONSOLE.print("Actualizar Cliente", style="purple")
                read_records(Tables.CLIENTES.value)
                client_id: int = int(input("ID del cliente a actualizar: "))
                CONSOLE.print(
                    "¿Qué campo desea modificar?\n1. Nombre\n2. Correo\n0. Cancelar"
                )
                campo = int(input("Seleccione una opción: "))
                if campo == 1:
                    nombre: str = input("Nuevo nombre: ").strip()
                    cursor.execute(
                        "UPDATE clientes SET nombre=%s WHERE id=%s", (nombre, client_id)
                    )
                elif campo == 2:
                    correo: str = input("Nuevo correo: ").strip()
                    cursor.execute(
                        "UPDATE clientes SET correo=%s WHERE id=%s", (correo, client_id)
                    )
                elif campo == 0:
                    CONSOLE.print("Operación cancelada.", style="yellow")
                    return
                else:
                    CONSOLE.print("❌Opción no válida!", style="red")
                    return
                cnx.commit()
                CONSOLE.print("✅Cliente actualizado con éxito!", style="green")
    except mysqlc.Error as err:
        CONSOLE.print(f"❌No se pudo actualizar el cliente: {err}", style="red")


def update_product():
    try:
        with get_connection() as cnx:
            cnx.database = DATABASE_NAME
            with cnx.cursor() as cursor:
                CONSOLE.print("Actualizar Producto", style="purple")
                read_records(Tables.PRODUCTOS.value)
                product_id: int = int(input("ID del producto a actualizar: "))
                CONSOLE.print(
                    "¿Qué campo desea modificar?\n1. Nombre\n2. Precio\n3. Stock\n0. Cancelar"
                )
                campo = int(input("Seleccione una opción: "))
                if campo == 1:
                    nombre: str = input("Nuevo nombre: ").strip()
                    cursor.execute(
                        "UPDATE productos SET nombre=%s WHERE id=%s",
                        (nombre, product_id),
                    )
                elif campo == 2:
                    precio: float = float(input("Nuevo precio: "))
                    cursor.execute(
                        "UPDATE productos SET precio=%s WHERE id=%s",
                        (precio, product_id),
                    )
                elif campo == 3:
                    stock: int = int(input("Nuevo stock: "))
                    cursor.execute(
                        "UPDATE productos SET stock=%s WHERE id=%s", (stock, product_id)
                    )
                elif campo == 0:
                    CONSOLE.print("Operación cancelada.", style="yellow")
                    return
                else:
                    CONSOLE.print("❌Opción no válida!", style="red")
                    return
                cnx.commit()
                CONSOLE.print("✅Producto actualizado con éxito!", style="green")
    except mysqlc.Error as err:
        CONSOLE.print(f"❌No se pudo actualizar el producto: {err}", style="red")


def delete_sale(sale_id: int):
    # Este método deshabilita una venta, cambia su estado a inactivo
    try:
        with get_connection() as cnx:
            cnx.database = DATABASE_NAME
            with cnx.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM ventas WHERE id=%s AND is_active=1",
                    (sale_id,),
                )
                exists = cursor.fetchone()[0]
                if exists == 0:
                    CONSOLE.print(
                        f"❌No existe una venta activa con ID {sale_id}.", style="red"
                    )
                    time.sleep(1)
                    return
                confirm = input("¿Estás seguro que deseas eliminar esta venta? (s/n): ").strip()
                if confirm.lower() != "s":
                    CONSOLE.print("Operación cancelada.", style="yellow")
                    return
                cursor.execute("UPDATE ventas SET is_active=0 WHERE id=%s", (sale_id,))
                cnx.commit()
        CONSOLE.print(
            f"✅Venta con ID {sale_id} eliminada correctamente.", style="green"
        )
        time.sleep(1)
    except mysqlc.Error as err:
        CONSOLE.print(f"❌Error al eliminar la venta: {err}", style="red")
        time.sleep(1)


def database_operation(operation: int):
    match operation:
        case 1:  # mostrar tablas
            menu_active_show: bool = True
            os.system("cls" if os.name == "nt" else "clear")
            while menu_active_show:
                CONSOLE.print(
                    "========================== TABLAS ==========================",
                    style="purple",
                )
                [
                    CONSOLE.print(f"{idx}. {tabla.value.capitalize()}")
                    for idx, tabla in enumerate(Tables, start=1)
                ]
                CONSOLE.print("0. Regresar")
                table_option: int = input("Seleccione una tabla: ")
                if not table_option.isdigit():
                    CONSOLE.print("⚠️No Ingresó una opción", style="dark_orange")
                    time.sleep(1)
                    continue
                table_selected: str = None
                match int(table_option):
                    case 0:
                        menu_active_show = False
                    case 1:
                        table_selected = Tables.CLIENTES.value
                    case 2:
                        table_selected = Tables.PRODUCTOS.value
                    case 3:
                        table_selected = Tables.VENTAS.value
                    case _:
                        CONSOLE.print(
                            "❌Opción No valida, la tabla no existe!", style="red"
                        )
                        table_selected = None
                if table_selected is not None:
                    read_records(table_name=table_selected)
        case 2:  # agregar producto/cliente
            os.system("cls" if os.name == "nt" else "clear")
            menu_active_add: bool = True
            while menu_active_add:
                CONSOLE.print(
                    "========================== Agregar Cliente/Producto ==========================",
                    style="purple",
                )
                CONSOLE.print("1. Cliente\n2. Producto\n0. Regresar")
                opcion_add: int = input("Seleccione una opción: ").strip()
                if not opcion_add.isdigit():
                    CONSOLE.print("⚠️No Ingresó una opción", style="dark_orange")
                    time.sleep(1)
                    continue
                match int(opcion_add):
                    case 0:
                        menu_active_add = False
                    case 1:  # add cliente
                        create_client()
                    case 2:  # add producto
                        create_product()
                    case _:
                        CONSOLE.print("❌Opción no Valida!", style="red")
        case 3:  # registrar venta
            read_records(Tables.CLIENTES.value)
            client_id: int = int(input("Selecciona el ID del cliente: "))
            read_records(Tables.PRODUCTOS.value)
            product_id: int = int(input("Seleccione el ID del producto: "))
            quantity: int = int(input("Cantidad a comprar: "))
            create_sale_record(
                cliente_id=client_id, product_id=product_id, quantity=quantity
            )
        case 4:  # actualizar producto/cliente
            os.system("cls" if os.name == "nt" else "clear")
            menu_active_edit: bool = True
            while menu_active_edit:
                CONSOLE.print(
                    "========================== Editar Cliente/Producto ==========================",
                    style="purple",
                )
                CONSOLE.print("1. Cliente\n2. Producto\n0. Regresar")
                opcion_edit: int = input("Seleccione una opción: ").strip()
                if not opcion_edit.isdigit():
                    CONSOLE.print("⚠️No Ingresó una opción", style="dark_orange")
                    time.sleep(1)
                    continue
                match int(opcion_edit):
                    case 0:
                        menu_active_edit = False
                    case 1:
                        update_client()
                    case 2:
                        update_product()
                    case _:
                        CONSOLE.print("❌Opción no Valida!", style="red")
        case 5:  # Eliminar venta
            read_records(Tables.VENTAS.value)
            sale_id: int = int(input("Id de la venta: "))
            delete_sale(sale_id=sale_id)
        case _:
            CONSOLE.print("❌Opción no Valida!", style="red")
