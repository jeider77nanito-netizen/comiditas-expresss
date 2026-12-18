# CRUD de pedidos y avance de la entrega
import re
from flask import Blueprint, request, jsonify
from .db import consultar, ejecutar, conectar
from .auth import revisar_usuario, leer_json, error

pedidos = Blueprint("pedidos", __name__)

TIPOS = ["domicilio", "llevar", "mesa"]
REPARTIDORES = ["Carlos Ramírez", "Luis Fernández", "Daniela Mora"]
COSTO_DOMICILIO = 3000
DURACION_ENTREGA = 60   # segundos que dura el viaje simulado

# A que estados puede pasar un pedido (lo decide el administrador)
SIGUIENTES = {
    "pendiente": ["preparando", "cancelado"],
    "preparando": ["listo", "cancelado"],
    "listo": ["en_camino", "entregado", "cancelado"],
}

# Formato de direccion colombiana: Cra 5 #12-34 (valida el formato, no que exista)
PATRON_DIRECCION = re.compile(
    r"^(cra|carrera|kr|cl|calle|av|avenida|diag|diagonal|tv|transv|transversal|circular)\.?\s*\d+\s*[a-z]?"
    r"(\s*bis)?(\s*(sur|norte|este|oeste))?\s*#\s*\d+\s*[a-z]?\s*-\s*\d+(\s*(sur|norte|este|oeste))?$",
    re.IGNORECASE,
)


def direccion_valida(texto):
    return PATRON_DIRECCION.match(texto.strip()) is not None


def marcar_entregados():
    """Los pedidos en camino que ya cumplieron el tiempo del viaje pasan a entregado."""
    ejecutar(
        "UPDATE pedidos SET estado = 'entregado' WHERE estado = 'en_camino' "
        "AND TIMESTAMPDIFF(SECOND, hora_salida, UTC_TIMESTAMP()) >= %s",
        (DURACION_ENTREGA,),
    )


def armar_pedidos(filas):
    """Le agrega a cada pedido su codigo, su fecha en texto y la lista de productos."""
    if not filas:
        return []
    ids = [fila["id"] for fila in filas]
    marcas = ",".join(["%s"] * len(ids))
    detalle = consultar(
        "SELECT d.pedido_id, d.cantidad, d.precio_unitario, pr.nombre, pr.emoji "
        "FROM detalle_pedido d JOIN productos pr ON pr.id = d.producto_id "
        "WHERE d.pedido_id IN (" + marcas + ") ORDER BY d.id",
        tuple(ids),
    )
    for fila in filas:
        fila["codigo"] = "CE-%05d" % fila["id"]
        fila["fecha"] = fila["fecha"].strftime("%d/%m/%Y %H:%M")
        fila["duracion"] = DURACION_ENTREGA
        fila["items"] = []
        for d in detalle:
            if d["pedido_id"] == fila["id"]:
                fila["items"].append(
                    {"nombre": d["nombre"], "emoji": d["emoji"],
                     "cantidad": d["cantidad"], "precio_unitario": d["precio_unitario"]}
                )
        del fila["hora_salida"]   # el navegador solo necesita los segundos transcurridos
    return filas


SELECT_PEDIDOS = (
    "SELECT p.*, u.nombre AS cliente, "
    "TIMESTAMPDIFF(SECOND, p.hora_salida, UTC_TIMESTAMP()) AS segundos, "
    "TIMESTAMPDIFF(MINUTE, p.fecha, NOW()) AS minutos "
    "FROM pedidos p JOIN usuarios u ON u.id = p.usuario_id "
)


def buscar_pedido(id):
    filas = consultar(SELECT_PEDIDOS + "WHERE p.id = %s", (id,))
    return filas[0] if filas else None


@pedidos.route("/pedidos", methods=["GET"])
def listar():
    usuario, falla = revisar_usuario()
    if falla:
        return falla
    marcar_entregados()
    if usuario["rol"] == "admin":
        filas = consultar(SELECT_PEDIDOS + "ORDER BY p.id DESC LIMIT 200")
    else:
        filas = consultar(SELECT_PEDIDOS + "WHERE p.usuario_id = %s ORDER BY p.id DESC LIMIT 50", (usuario["id"],))
    return jsonify(armar_pedidos(filas))


@pedidos.route("/pedidos/<int:id>", methods=["GET"])
def ver(id):
    usuario, falla = revisar_usuario()
    if falla:
        return falla
    marcar_entregados()
    pedido = buscar_pedido(id)
    # Un cliente no puede ver pedidos de otros: se responde como si no existiera
    if pedido is None or (usuario["rol"] != "admin" and pedido["usuario_id"] != usuario["id"]):
        return error("Pedido no encontrado", 404)
    return jsonify(armar_pedidos([pedido])[0])


@pedidos.route("/pedidos", methods=["POST"])
def crear():
    usuario, falla = revisar_usuario("cliente")
    if falla:
        return falla
    datos = leer_json()
    tipo = str(datos.get("tipo", ""))
    direccion = str(datos.get("direccion", "")).strip()
    items = datos.get("items")

    if tipo not in TIPOS:
        return error("El tipo de pedido no es válido", 400)
    if tipo == "domicilio" and not direccion_valida(direccion):
        return error("La dirección no tiene el formato correcto. Ejemplo: Cra 5 #12-34", 400)
    if tipo != "domicilio":
        direccion = ""
    if not isinstance(items, list) or len(items) == 0 or len(items) > 50:
        return error("El carrito está vacío", 400)

    # Se juntan las cantidades por producto
    cantidades = {}
    for item in items:
        try:
            producto_id = int(item.get("producto_id"))
            cantidad = int(item.get("cantidad"))
        except (TypeError, ValueError, AttributeError):
            return error("Hay un producto mal formado en el carrito", 400)
        if cantidad < 1 or cantidad > 20:
            return error("La cantidad de cada producto debe ser entre 1 y 20", 400)
        cantidades[producto_id] = cantidades.get(producto_id, 0) + cantidad

    # Los precios se toman de la base de datos, no del navegador
    marcas = ",".join(["%s"] * len(cantidades))
    productos = consultar(
        "SELECT id, nombre, precio, disponible FROM productos WHERE activo = 1 AND id IN (" + marcas + ")",
        tuple(cantidades.keys()),
    )
    if len(productos) != len(cantidades):
        return error("Un producto del carrito ya no existe. Revisa tu carrito", 400)
    total = 0
    for p in productos:
        if not p["disponible"]:
            return error(p["nombre"] + " está agotado. Quítalo del carrito", 400)
        total = total + p["precio"] * cantidades[p["id"]]
    if tipo == "domicilio":
        total = total + COSTO_DOMICILIO

    # Todo se guarda junto: si algo falla, no queda un pedido a medias
    conexion = conectar()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO pedidos (usuario_id, tipo, direccion, total) VALUES (%s, %s, %s, %s)",
            (usuario["id"], tipo, direccion, total),
        )
        pedido_id = cursor.lastrowid
        for p in productos:
            cursor.execute(
                "INSERT INTO detalle_pedido (pedido_id, producto_id, cantidad, precio_unitario) "
                "VALUES (%s, %s, %s, %s)",
                (pedido_id, p["id"], cantidades[p["id"]], p["precio"]),
            )
        conexion.commit()
    except Exception:
        conexion.rollback()
        return error("No se pudo guardar el pedido, intenta de nuevo", 500)
    finally:
        conexion.close()

    return jsonify(armar_pedidos([buscar_pedido(pedido_id)])[0]), 201


@pedidos.route("/pedidos/<int:id>", methods=["PUT"])
def editar(id):
    usuario, falla = revisar_usuario()
    if falla:
        return falla
    marcar_entregados()
    pedido = buscar_pedido(id)
    if pedido is None or (usuario["rol"] != "admin" and pedido["usuario_id"] != usuario["id"]):
        return error("Pedido no encontrado", 404)
    datos = leer_json()

    if usuario["rol"] == "admin":
        # El administrador cambia el estado (y el repartidor cuando sale en camino)
        nuevo = str(datos.get("estado", ""))
        if nuevo not in SIGUIENTES.get(pedido["estado"], []):
            return error("No se puede pasar de '" + pedido["estado"] + "' a '" + nuevo + "'", 400)
        if nuevo == "en_camino":
            repartidor = str(datos.get("repartidor", ""))
            if pedido["tipo"] != "domicilio":
                return error("Solo los domicilios van en camino", 400)
            if repartidor not in REPARTIDORES:
                return error("Elige un repartidor de la lista", 400)
            ejecutar(
                "UPDATE pedidos SET estado = 'en_camino', repartidor = %s, hora_salida = UTC_TIMESTAMP() WHERE id = %s",
                (repartidor, id),
            )
        else:
            if nuevo == "entregado" and pedido["tipo"] == "domicilio":
                return error("Los domicilios se entregan solos al terminar el viaje", 400)
            ejecutar("UPDATE pedidos SET estado = %s WHERE id = %s", (nuevo, id))
    else:
        # El cliente solo puede cambiar la direccion mientras el pedido esta pendiente
        if pedido["estado"] != "pendiente" or pedido["tipo"] != "domicilio":
            return error("Solo puedes cambiar la dirección de un domicilio pendiente", 400)
        direccion = str(datos.get("direccion", "")).strip()
        if not direccion_valida(direccion):
            return error("La dirección no tiene el formato correcto. Ejemplo: Cra 5 #12-34", 400)
        ejecutar("UPDATE pedidos SET direccion = %s WHERE id = %s", (direccion, id))

    return jsonify(armar_pedidos([buscar_pedido(id)])[0])


@pedidos.route("/pedidos/<int:id>/cancelar", methods=["PUT"])
def cancelar(id):
    usuario, falla = revisar_usuario()
    if falla:
        return falla
    pedido = buscar_pedido(id)
    if pedido is None or (usuario["rol"] != "admin" and pedido["usuario_id"] != usuario["id"]):
        return error("Pedido no encontrado", 404)
    if usuario["rol"] == "admin":
        puede = pedido["estado"] in ["pendiente", "preparando", "listo"]
    else:
        puede = pedido["estado"] == "pendiente"
    if not puede:
        return error("Este pedido ya no se puede cancelar", 400)
    ejecutar("UPDATE pedidos SET estado = 'cancelado' WHERE id = %s", (id,))
    return jsonify(armar_pedidos([buscar_pedido(id)])[0])


@pedidos.route("/pedidos/<int:id>", methods=["DELETE"])
def borrar(id):
    usuario, falla = revisar_usuario("admin")
    if falla:
        return falla
    pedido = buscar_pedido(id)
    if pedido is None:
        return error("Pedido no encontrado", 404)
    if pedido["estado"] not in ["cancelado", "entregado"]:
        return error("Solo se pueden borrar pedidos cancelados o entregados", 400)
    ejecutar("DELETE FROM pedidos WHERE id = %s", (id,))
    return jsonify({"mensaje": "Pedido borrado"})


@pedidos.route("/repartidores", methods=["GET"])
def repartidores():
    usuario, falla = revisar_usuario("admin")
    if falla:
        return falla
    return jsonify(REPARTIDORES)
