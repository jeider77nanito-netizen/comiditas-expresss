# Comiditas Express - API (Flask)
# Para correrla:  python app.py
import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from .auth import auth
from .productos import productos
from .pedidos import pedidos

app = Flask(__name__)
CARPETA_FRONTEND = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

# Solo el frontend puede llamar a la API (direcciones separadas por coma en .env)
direcciones = os.getenv("FRONTEND_URL", "http://localhost:5500").split(",")
CORS(app, origins=direcciones)

app.register_blueprint(auth, url_prefix="/api")
app.register_blueprint(productos, url_prefix="/api")
app.register_blueprint(pedidos, url_prefix="/api")


@app.route("/")
def inicio():
    # Sirve la pantalla principal cuando frontend y backend están publicados juntos.
    return send_from_directory(CARPETA_FRONTEND, "index.html")


@app.route("/<path:ruta_frontend>")
def servir_frontend(ruta_frontend):
    # Permite abrir las páginas HTML y los recursos CSS/JS desde el mismo dominio.
    return send_from_directory(CARPETA_FRONTEND, ruta_frontend)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
