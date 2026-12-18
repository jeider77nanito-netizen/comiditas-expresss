# Conexion a la base de datos MySQL
import os
import ssl
import pymysql
from dotenv import load_dotenv

# Lee los datos del archivo .env (usuario, clave, etc.)
load_dotenv()


def conectar(usar_base=True):
    datos = {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "comiditas"),
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
    }
    if not usar_base:
        del datos["database"]
    # En la nube (TiDB) la conexion debe ir cifrada con SSL
    if os.getenv("DB_SSL") == "1":
        datos["ssl"] = ssl.create_default_context()
    return pymysql.connect(**datos)


def consultar(sql, valores=()):
    """Ejecuta un SELECT y devuelve una lista de diccionarios."""
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, valores)
        return cursor.fetchall()
    finally:
        conexion.close()


def ejecutar(sql, valores=()):
    """Ejecuta un INSERT, UPDATE o DELETE y devuelve el id nuevo (si hay)."""
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, valores)
        conexion.commit()
        return cursor.lastrowid
    finally:
        conexion.close()
