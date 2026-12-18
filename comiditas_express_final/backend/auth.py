# Registro, inicio de sesion y revision del token
import os
import datetime
import jwt
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from .db import consultar, ejecutar

auth = Blueprint("auth", __name__)


def error(mensaje, codigo):
    return jsonify({"error": mensaje}), codigo


def leer_json():
    """Devuelve el JSON que envio el navegador, o un diccionario vacio si no sirve."""
    datos = request.get_json(silent=True)
    if isinstance(datos, dict):
        return datos
    return {}


def crear_token(usuario):
    """Crea un token firmado que dura 8 horas."""
    datos = {
        "id": usuario["id"],
        "rol": usuario["rol"],
        "nombre": usuario["nombre"],
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8),
    }
    return jwt.encode(datos, os.getenv("JWT_SECRET"), algorithm="HS256")


def revisar_usuario(rol=None):
    """Revisa el token que llega en la cabecera Authorization.
    Devuelve (usuario, None) si todo esta bien, o (None, respuesta_de_error).
    Si se pide un rol (por ejemplo "admin"), tambien revisa que coincida."""
    cabecera = request.headers.get("Authorization", "")
    if not cabecera.startswith("Bearer "):
        return None, error("Debes iniciar sesión", 401)
    token = cabecera[7:]
    try:
        usuario = jwt.decode(token, os.getenv("JWT_SECRET"), algorithms=["HS256"])
    except jwt.PyJWTError:
        return None, error("Tu sesión expiró, inicia sesión de nuevo", 401)
    if rol is not None and usuario["rol"] != rol:
        return None, error("No tienes permiso para hacer esto", 403)
    return usuario, None


def datos_publicos(usuario):
    """Datos del usuario que si se pueden enviar al navegador (sin la contrasena)."""
    return {
        "id": usuario["id"],
        "nombre": usuario["nombre"],
        "correo": usuario["correo"],
        "telefono": usuario["telefono"],
        "direccion": usuario["direccion"],
        "rol": usuario["rol"],
    }


@auth.route("/registro", methods=["POST"])
def registro():
    datos = leer_json()
    nombre = str(datos.get("nombre", "")).strip()
    correo = str(datos.get("correo", "")).strip().lower()
    password = str(datos.get("password", ""))
    telefono = str(datos.get("telefono", "")).strip()
    direccion = str(datos.get("direccion", "")).strip()

    if nombre == "" or len(nombre) > 100:
        return error("Escribe tu nombre (máximo 100 letras)", 400)
    if "@" not in correo or "." not in correo or len(correo) > 120:
        return error("El correo no es válido", 400)
    if len(password) < 6:
        return error("La contraseña debe tener mínimo 6 caracteres", 400)
    if len(telefono) > 20 or len(direccion) > 150:
        return error("El teléfono o la dirección son muy largos", 400)

    if consultar("SELECT id FROM usuarios WHERE correo = %s", (correo,)):
        return error("Ya existe una cuenta con ese correo", 409)

    # Se guarda el hash, nunca la contrasena
    password_hash = generate_password_hash(password)
    nuevo_id = ejecutar(
        "INSERT INTO usuarios (nombre, correo, password_hash, telefono, direccion, rol) "
        "VALUES (%s, %s, %s, %s, %s, 'cliente')",
        (nombre, correo, password_hash, telefono, direccion),
    )
    usuario = consultar("SELECT * FROM usuarios WHERE id = %s", (nuevo_id,))[0]
    return jsonify({"token": crear_token(usuario), "usuario": datos_publicos(usuario)}), 201


@auth.route("/login", methods=["POST"])
def login():
    datos = leer_json()
    correo = str(datos.get("correo", "")).strip().lower()
    password = str(datos.get("password", ""))

    filas = consultar("SELECT * FROM usuarios WHERE correo = %s", (correo,))
    # Mismo mensaje si falla el correo o la contrasena, para no dar pistas
    if not filas or not check_password_hash(filas[0]["password_hash"], password):
        return error("Correo o contraseña incorrectos", 401)

    usuario = filas[0]
    return jsonify({"token": crear_token(usuario), "usuario": datos_publicos(usuario)})


@auth.route("/yo", methods=["GET"])
def yo():
    usuario, falla = revisar_usuario()
    if falla:
        return falla
    filas = consultar("SELECT * FROM usuarios WHERE id = %s", (usuario["id"],))
    if not filas:
        return error("La cuenta ya no existe", 401)
    return jsonify(datos_publicos(filas[0]))
