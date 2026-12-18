# Crea el usuario administrador del restaurante.
# Uso (desde la carpeta backend):  python crear_admin.py
# La contrasena se escribe en la consola y no queda guardada en ningun archivo.
import getpass
from werkzeug.security import generate_password_hash
from db import consultar, ejecutar


def main():
    nombre = input("Nombre del administrador: ").strip()
    correo = input("Correo: ").strip().lower()
    password = getpass.getpass("Contraseña (mínimo 6 caracteres): ")
    repetida = getpass.getpass("Repite la contraseña: ")

    if nombre == "" or "@" not in correo:
        print("Nombre o correo no válidos.")
        return
    if len(password) < 6 or password != repetida:
        print("La contraseña es muy corta o no coincide.")
        return
    if consultar("SELECT id FROM usuarios WHERE correo = %s", (correo,)):
        print("Ya existe un usuario con ese correo.")
        return

    ejecutar(
        "INSERT INTO usuarios (nombre, correo, password_hash, rol) VALUES (%s, %s, %s, 'admin')",
        (nombre, correo, generate_password_hash(password)),
    )
    print("Administrador creado. Ya puede entrar al panel.")


if __name__ == "__main__":
    main()
