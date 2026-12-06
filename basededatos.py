"""Acceso a la base de datos SQLite del Gimnasio Municipal de Berisso.

Contiene la conexión, la creación de tablas y una migración segura que no borra
ni modifica ningún dato existente.
"""

import os
import shutil
import sqlite3
import sys
import unicodedata
from datetime import datetime

# Ruta donde se encuentra la base de datos SQLite del proyecto.
# La variable de entorno GM_DB_PATH permite usar otra base (por ejemplo, para
# pruebas automáticas) sin tocar la base real.
def _ruta_bd_por_defecto():
    """Devuelve la ruta de la base que el programa debe usar.

    Corriendo como .py: «inscripciones.db» al lado de este archivo.
    Corriendo como .exe (PyInstaller): la base empaquetada se extrae a una
    carpeta temporal que se BORRA al cerrar el programa, por eso los cambios
    se perdían. Ahora la base vive al lado del .exe: si no existe, se copia
    ahí la base empaquetada la primera vez, y desde entonces se usa esa copia.
    """
    if getattr(sys, "frozen", False):
        carpeta_exe = os.path.dirname(os.path.abspath(sys.executable))
        destino = os.path.join(carpeta_exe, "inscripciones.db")
        if not os.path.exists(destino):
            empaquetada = os.path.join(getattr(sys, "_MEIPASS", carpeta_exe),
                                       "inscripciones.db")
            if os.path.exists(empaquetada):
                shutil.copy2(empaquetada, destino)
        return destino
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "inscripciones.db")


ruta_bd = os.environ.get("GM_DB_PATH") or _ruta_bd_por_defecto()

# Versión del esquema. 0 = base original; 1 = con índices de integridad.
VERSION_ESQUEMA = 1


def normalizar(texto):
    """Pasa a minúsculas y quita acentos para comparar textos sin distinguirlos.

    «Núñez», «NUNEZ» y «nunez» dan el mismo resultado. Acepta None.
    """
    if texto is None:
        return ""
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower().strip()


def conectar():
    """Abre y retorna una conexión con la base de datos."""
    conexion = sqlite3.connect(ruta_bd, timeout=15)
    # Activamos las claves foráneas de SQLite para respetar las relaciones.
    conexion.execute("PRAGMA foreign_keys = ON")
    # Función SQL propia para buscar y ordenar sin distinguir mayúsculas ni acentos.
    conexion.create_function("norm", 1, normalizar, deterministic=True)
    return conexion


def crear_tablas():
    """Crea todas las tablas necesarias para el funcionamiento del proyecto."""
    conexion = conectar()
    cursor = conexion.cursor()
    try:
        # Curso se crea primero porque Comision depende de esta tabla.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Curso (
                id_curso INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                criterio TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Persona (
                id_persona INTEGER PRIMARY KEY AUTOINCREMENT,
                dni TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                fecha_nac DATE,
                direccion TEXT,
                localidad TEXT,
                telefono TEXT,
                email TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Comision (
                id_comision INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL,
                cupo_total INTEGER NOT NULL,
                cupo_seleccion INTEGER NOT NULL,
                id_curso INTEGER NOT NULL,
                FOREIGN KEY (id_curso) REFERENCES Curso(id_curso)
                    ON DELETE CASCADE ON UPDATE CASCADE
            )
        """)
        # estado 0 = pendiente de selección o en lista de espera;
        # estado 1 = seleccionado.
        # UNIQUE(id_persona) impide que una persona se inscriba en más de un curso.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Inscripcion (
                id_inscripcion INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha_hora DATETIME DEFAULT (datetime(CURRENT_TIMESTAMP, 'localtime')),
                estado INTEGER NOT NULL DEFAULT 0,
                id_persona INTEGER NOT NULL,
                id_comision INTEGER NOT NULL,
                FOREIGN KEY (id_persona) REFERENCES Persona(id_persona)
                    ON DELETE CASCADE ON UPDATE CASCADE,
                FOREIGN KEY (id_comision) REFERENCES Comision(id_comision)
                    ON DELETE CASCADE ON UPDATE CASCADE,
                UNIQUE(id_persona)
            )
        """)
        conexion.commit()
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"Error al crear las tablas: {e}")
    finally:
        conexion.close()

    # Migración segura (solo agrega índices; nunca borra ni cambia datos).
    migrar_esquema()


# ----------------------------------------------------------------------
# Migración segura
# ----------------------------------------------------------------------

# Índices que agregan integridad (evitan duplicados) y velocidad de búsqueda.
# (nombre, sentencia SQL, ¿es un índice único que podría fallar por duplicados?)
_INDICES = (
    ("ux_curso_nombre",
     "CREATE UNIQUE INDEX IF NOT EXISTS ux_curso_nombre ON Curso (lower(nombre))",
     True),
    ("ux_comision_curso_codigo",
     "CREATE UNIQUE INDEX IF NOT EXISTS ux_comision_curso_codigo "
     "ON Comision (id_curso, lower(codigo))",
     True),
    ("ix_inscripcion_comision",
     "CREATE INDEX IF NOT EXISTS ix_inscripcion_comision "
     "ON Inscripcion (id_comision, estado)",
     False),
    ("ix_persona_apellido_nombre",
     "CREATE INDEX IF NOT EXISTS ix_persona_apellido_nombre "
     "ON Persona (apellido, nombre)",
     False),
)


def respaldar_base():
    """Guarda una copia de la base en «copias_de_seguridad/» y retorna su ruta.

    Se usa la API de copia de SQLite, que es consistente aunque la base esté
    abierta. Retorna None si la base no existe, está vacía o falla la copia.
    """
    try:
        if not os.path.isfile(ruta_bd) or os.path.getsize(ruta_bd) == 0:
            return None
        carpeta = os.path.join(os.path.dirname(os.path.abspath(ruta_bd)),
                               "copias_de_seguridad")
        os.makedirs(carpeta, exist_ok=True)
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")
        destino = os.path.join(carpeta, f"inscripciones_{marca}.db")
        origen = sqlite3.connect(ruta_bd)
        copia = sqlite3.connect(destino)
        try:
            origen.backup(copia)
        finally:
            copia.close()
            origen.close()
        return destino
    except (OSError, sqlite3.Error) as e:
        print(f"No se pudo crear la copia de seguridad: {e}")
        return None


def migrar_esquema():
    """Aplica los índices de integridad una sola vez por base de datos.

    - Antes de tocar nada, hace una copia de seguridad de la base existente.
    - Solo agrega índices: no borra, no reemplaza y no modifica registros.
    - Si una base ya tuviera datos duplicados que impidan un índice único,
      se omite ese índice (los datos se respetan) y se informa por consola.
    Retorna True si se aplicó la migración, False si ya estaba aplicada.
    """
    conexion = conectar()
    try:
        version = conexion.execute("PRAGMA user_version").fetchone()[0]
        if version >= VERSION_ESQUEMA:
            return False
        conexion.close()
        respaldar_base()
        conexion = conectar()
        for nombre, sql, es_unico in _INDICES:
            try:
                conexion.execute(sql)
            except sqlite3.IntegrityError:
                print(f"Índice «{nombre}» omitido: existen datos duplicados "
                      "que deben corregirse primero.")
            except sqlite3.Error as e:
                print(f"No se pudo crear el índice «{nombre}»: {e}")
        conexion.execute(f"PRAGMA user_version = {VERSION_ESQUEMA}")
        conexion.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error en la migración de la base de datos: {e}")
        return False
    finally:
        conexion.close()


if __name__ == "__main__":
    crear_tablas()
