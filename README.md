# Taller - SQL desde Python

[Descripcion & Requisitos](Taller_2.pdf)

## Requisitos

- **Python:** 3.13
- **Dependencias:**
  - [Typer](https://typer.tiangolo.com/)
  - [mysql-connector-python](https://pypi.org/project/mysql-connector-python/)
  - [python-decouple](https://pypi.org/project/python-decouple/)
  - [UV](https://docs.astral.sh/uv/) (opcional para ejecución rápida)

## Instalación de dependencias

Con **UV**:
```sh
uv sync
```
> [!NOTE]
> uv crea automaticamente el ambiente virtual tomando como referencia la versión establecida en el archivo `.python-version`, e instalada las librerías y las depencia usadas(`uv.lock, pyproject.toml`) en este proyecto. 

Con **pip**:
```sh
pip install -r requirements.txt
```

> [!NOTE]
> Hay que crear y activar el ambiente virtual
```sh
python -m venv .venv
```
- **Windows:**
  ```sh
  .venv\Scripts\activate
  ```
- **Linux/MacOS:**
  ```sh
  source .venv/bin/activate
  ```

## Ejecución

### 1. Configuración Inicial

Ejecuta una sola vez para crear la base de datos, tablas y datos de prueba:

Con **UV**:
```sh
uv run main.py --setup
```

Con **Python**:
```sh
python main.py --setup
```

### 2. Ejecutar el programa

Con **UV**:
```sh
uv run main.py
```

Con **Python**:
```sh
python main.py
```

---
## Configuración del archivo `.env`

Crea un archivo llamado `.env` en la raíz del proyecto con el siguiente contenido:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PSSWD=tu_contraseña
DB_NAME=Ejercicio_Uniandes
```

- **DB_HOST**: Dirección del servidor MySQL (usualmente `localhost`).
- **DB_PORT**: Puerto de MySQL (por defecto `3306`).
- **DB_USER**: Usuario de la base de datos.
- **DB_PSSWD**: Contraseña del usuario.
- **DB_NAME**: Nombre de la base de datos.

> [!NOTE] Si no configuras el archivo `.env`, la aplicación usará valores por defecto.
---