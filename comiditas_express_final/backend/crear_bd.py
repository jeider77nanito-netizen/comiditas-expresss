# Crea las tablas y carga los productos iniciales.
# Uso (desde la carpeta backend):  python crear_bd.py
import os
from db import conectar

CARPETA_SQL = os.path.join(os.path.dirname(__file__), "..", "database")


def leer_sentencias(nombre_archivo):
    """Lee un archivo .sql y devuelve la lista de sentencias."""
    ruta = os.path.join(CARPETA_SQL, nombre_archivo)
    lineas = []
    for linea in open(ruta, encoding="utf-8"):
        if not linea.strip().startswith("--"):   # quita los comentarios
            lineas.append(linea)
    texto = "".join(lineas)
    sentencias = []
    for s in texto.split(";\n"):
        if s.strip():
            sentencias.append(s)
    return sentencias


def main():
    nombre_bd = os.getenv("DB_NAME", "comiditas")
    print("Esto BORRA las tablas de la base de datos '" + nombre_bd + "' y las crea de nuevo.")
    if input("Escribe si para continuar: ").strip().lower() != "si":
        print("Cancelado.")
        return

    # Crea la base de datos si no existe (en la nube ya viene creada)
    try:
        conexion = conectar(usar_base=False)
        conexion.cursor().execute("CREATE DATABASE IF NOT EXISTS " + nombre_bd + " CHARACTER SET utf8mb4")
        conexion.close()
    except Exception as error:
        print("No se pudo crear la base de datos (se sigue de todos modos):", error)

    conexion = conectar()
    cursor = conexion.cursor()
    for archivo in ["tablas.sql", "datos.sql"]:
        for sentencia in leer_sentencias(archivo):
            cursor.execute(sentencia)
        print("Listo:", archivo)
    conexion.commit()
    conexion.close()
    print("Base de datos lista.")


if __name__ == "__main__":
    main()
