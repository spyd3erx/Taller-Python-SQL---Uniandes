import mysql.connector as mysqlc
from mysql.connector import errorcode
from decouple import config
from decimal import Decimal
from datetime import date
import time
import os
from rich.console import Console

# Global Config
CONSOLE = Console()
DATABASE_NAME = config("DB_NAME") if config("DB_NAME") else "Ejercicio_Uniandes"


def get_connection():
    # Obtener una instancia de conexión de la base de datos
    try:
        cnx = mysqlc.connect(
            host=config("DB_HOST", default="localhost", cast=str),
            port=config("DB_PORT", default=3306, cast=int),
            user=config("DB_USER", default="root", cast=str),
            password=config("DB_PSSWD", default="", cast=str),
            connection_timeout=10,
            raise_on_warnings=True,
        )
        CONSOLE.print("✅Connection established successfully!", style="green")
        time.sleep(1)
        os.system("cls" if os.name == "nt" else "clear")
        return cnx
    except mysqlc.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            CONSOLE.print(
                "❌Something is wrong with your user name or password", style="red"
            )
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            CONSOLE.print("❌Database does not exist", style="red")
        else:
            print(err)
        time.sleep(1)
        os.system("cls" if os.name == "nt" else "clear")
        return None


def create_database(cursor, DB_NAME):
    # Crear database
    try:
        cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARACTER SET 'UTF8MB4'")
    except mysqlc.Error as err:
        print("❌Failed creating database: {}".format(err))
        exit(1)


def database_tables() -> dict:
    # Definición de las tablas requeridas
    TABLES: dict = dict()

    # Clientes Table
    TABLES["clientes"] = """
        CREATE TABLE IF NOT EXISTS Clientes (
            id INT NOT NULL AUTO_INCREMENT,
            nombre VARCHAR(30) NOT NULL,
            correo VARCHAR(55) NOT NULL UNIQUE,
            PRIMARY KEY(id)

        )
    """
    TABLES["productos"] = """
        CREATE TABLE IF NOT EXISTS Productos (
            id INT NOT NULL AUTO_INCREMENT,
            nombre VARCHAR(25) NOT NULL UNIQUE,
            precio DECIMAL(9, 2),
            stock INT NOT NULL,
            PRIMARY KEY(id)
        )

    """

    TABLES["ventas"] = """
        CREATE TABLE IF NOT EXISTS Ventas (
            id INT NOT NULL AUTO_INCREMENT,
            cliente_id INT NOT NULL,
            producto_id INT NOT NULL,
            cantidad INT NOT NULL,
            fecha_venta DATE NOT NULL,
            is_active TINYINT(1) NOT NULL DEFAULT 1,
            PRIMARY KEY(id),
            CONSTRAINT ventas_cliente_fk FOREIGN KEY (cliente_id)
                REFERENCES Clientes (id),
            CONSTRAINT ventas_producto_fk FOREIGN KEY (producto_id)
                REFERENCES Productos (id)
        )
    """

    return TABLES


def create_tables(tables_: dict, db_connecction):
    if not db_connecction:
        CONSOLE.print("❌Could not connect to the database.", style="red")
        return
    with db_connecction.cursor() as cursor:
        for table_name, table_sql in tables_.items():
            try:
                CONSOLE.print(
                    f"ℹ️Creating the {table_name} table: ", style="green", end=""
                )
                cursor.execute(table_sql)
            except mysqlc.Error as err:
                if err.errno == errorcode.ER_TABLE_EXISTS_ERROR:
                    CONSOLE.print("⚠️already exists.", style="dark_orange")
                else:
                    print(err.msg)
            else:
                CONSOLE.print("OK", style="green")


def update_product_stock(cursor, product_id: int, purchased_products: int):
    cursor.execute("SELECT stock from productos WHERE id=%s", (product_id,))
    current_stock = cursor.fetchone()[0]

    if purchased_products > current_stock:
        CONSOLE.print("No hay Stock suficiente!", style="red")
        time.sleep(1)
        return False
    else:
        current_stock -= purchased_products
        cursor.execute(
            "UPDATE productos SET stock=%s WHERE id=%s", (current_stock, product_id)
        )
        CONSOLE.print("✅Stock actualizado con exito!", style="green")
        time.sleep(1)
        return True


def create_dummy_data(cursor):
    # Cargar datos de prueba
    clientes: list = [
        ("Marta Correa", "martac21@gmail.com"),
        ("Carolina Aria", "caro10arias@hotmail.com"),
        ("Jose Vega", "vegajose@gmail.com"),
    ]

    productos: list = [
        ("Macbook Air M1", Decimal("2999999.99"), 3),
        ("Samsung S24", Decimal("1900000.00"), 12),
        ("Nintendo Switch OLED", Decimal("980000.00"), 15),
    ]

    try:
        CONSOLE.print("ℹ️Cargando datos Dummy:", style="green", end=" ")
        # Insertar Clientes
        cursor.executemany(
            "INSERT INTO clientes(nombre, correo) VALUES(%s, %s)", clientes
        )
        # Insertar Productos
        cursor.executemany(
            "INSERT INTO productos(nombre, precio, stock) VALUES(%s,%s,%s)", productos
        )

        # registrar ventas
        cursor.execute(
            "INSERT INTO ventas(cliente_id, producto_id, cantidad, fecha_venta) VALUES(%s,%s,%s,%s)",
            (1, 2, 1, date.today()),
        )
        cursor.execute(
            "INSERT INTO ventas(cliente_id, producto_id, cantidad, fecha_venta) VALUES(%s,%s,%s,%s)",
            (2, 3, 3, date.today()),
        )

        # Actualizar stock
        update_product_stock(cursor, 2, 1)  # producto(2), cantidad(1)
        update_product_stock(cursor, 3, 3)  # producto(3), cantidad(3)
        CONSOLE.print("OK", style="green")
    except mysqlc.Error as err:
        CONSOLE.print(err, style="red")


def setup_database():
    cnx = get_connection()
    tables: dict = database_tables()

    try:
        cursor = cnx.cursor()
        cursor.execute(f"USE {DATABASE_NAME}")
    except mysqlc.Error as err:
        CONSOLE.print(f"❌Database {DATABASE_NAME} does not exists.", style="red")
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            create_database(cursor=cursor, DB_NAME=DATABASE_NAME)
            CONSOLE.print(
                f"✅Database {DATABASE_NAME} created successfully.", style="green"
            )
            cnx.database = DATABASE_NAME
        else:
            print(err)
            exit(1)
    create_tables(tables_=tables, db_connecction=cnx)
    create_dummy_data(cursor=cursor)
    cnx.commit()
    cursor.close()
    cnx.close()


# Ejecutar el setup desde aquí
if __name__ == "__main__":
    setup_database()
