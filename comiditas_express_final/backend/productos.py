# CRUD de productos (el menu del restaurante)
from flask import Blueprint, request, jsonify
from .db import consultar, ejecutar
from .auth import revisar_usuario, leer_json, error

productos = Blueprint("productos", __name__)

CATEGORIAS = ["Hamburguesas", "Combos", "Perros y Más", "Acompañantes", "Bebidas", "Postres"]


def revisar_producto(datos):
    """Revisa los datos que llegan del formulario.
    Devuelve (valores, None) si estan bien o (None, mensaje) si hay un error."""
    nombre = str(datos.get("nombre", "")).strip()
    categoria = str(datos.get("categoria", "")).strip()
    descripcion = str(datos.get("descripcion", "")).strip()
    emoji = str(datos.get("emoji", "")).strip() or "🍽️"

    if nombre == "" or len(nombre) > 100:
        return None, "El nombre es obligatorio (máximo 100 letras)"
    if categoria not in CATEGORIAS:
        return None, "La categoría no es válida"
    if len(descripcion) > 255:
        return None, "La descripción es muy larga (máximo 255 letras)"
    if len(emoji) > 10:
        return None, "El emoji es muy largo"
    try:
        precio = int(datos.get("precio"))
    except (TypeError, ValueError):
        return None, "El precio debe ser un número"
    if precio <= 0 or precio > 1000000:
        return None, "El precio debe estar entre 1 y 1.000.000"

    disponible = 1 if datos.get("disponible", True) else 0
    return (nombre, categoria, descripcion, precio, emoji, disponible), None


@productos.route("/productos", methods=["GET"])
def listar():
    filas = consultar("SELECT * FROM productos WHERE activo = 1 ORDER BY categoria, id")
    return jsonify(filas)


@productos.route("/productos/<int:id>", methods=["GET"])
def ver(id):
    filas = consultar("SELECT * FROM productos WHERE id = %s AND activo = 1", (id,))
    if not filas:
        return error("Producto no encontrado", 404)
    return jsonify(filas[0])


@productos.route("/productos", methods=["POST"])
def crear():
    usuario, falla = revisar_usuario("admin")
    if falla:
        return falla
    valores, problema = revisar_producto(leer_json())
    if problema:
        return error(problema, 400)
    nuevo_id = ejecutar(
        "INSERT INTO productos (nombre, categoria, descripcion, precio, emoji, disponible) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        valores,
    )
    return jsonify(consultar("SELECT * FROM productos WHERE id = %s", (nuevo_id,))[0]), 201


@productos.route("/productos/<int:id>", methods=["PUT"])
def editar(id):
    usuario, falla = revisar_usuario("admin")
    if falla:
        return falla
    if not consultar("SELECT id FROM productos WHERE id = %s AND activo = 1", (id,)):
        return error("Producto no encontrado", 404)
    valores, problema = revisar_producto(leer_json())
    if problema:
        return error(problema, 400)
    ejecutar(
        "UPDATE productos SET nombre = %s, categoria = %s, descripcion = %s, precio = %s, "
        "emoji = %s, disponible = %s WHERE id = %s",
        valores + (id,),
    )
    return jsonify(consultar("SELECT * FROM productos WHERE id = %s", (id,))[0])


@productos.route("/productos/<int:id>", methods=["DELETE"])
def borrar(id):
    usuario, falla = revisar_usuario("admin")
    if falla:
        return falla
    if not consultar("SELECT id FROM productos WHERE id = %s AND activo = 1", (id,)):
        return error("Producto no encontrado", 404)
    # No se borra de verdad: asi los pedidos viejos siguen mostrando el producto
    ejecutar("UPDATE productos SET activo = 0 WHERE id = %s", (id,))
    return jsonify({"mensaje": "Producto eliminado del menú"})
