# 🍔 Comiditas Express

App web de domicilios para un restaurante de comida rápida. El cliente se registra, hace pedidos
y ve la entrega en un mapa ficticio; el administrador gestiona los productos y los pedidos.
La entrega es una **simulación** (no hay GPS ni pagos reales).

Aprendiz: Jeider Muñoz · ADSO · Ficha 3186634 · SENA 2026

## Tecnologías

- Frontend: HTML, CSS y JavaScript puro
- Backend: Python con Flask (API que responde JSON)
- Base de datos: MySQL
- Contraseñas guardadas con hash (`werkzeug.security`) y sesión con token JWT

## Qué hace

| Cliente | Administrador |
|---|---|
| Registrarse e iniciar sesión | Iniciar sesión |
| Ver el menú y armar el carrito | Crear, editar y eliminar productos (CRUD) |
| Hacer pedidos (domicilio, para llevar o en mesa) | Ver pedidos, cambiar su estado y despacharlos |
| Ver sus pedidos, cambiar la dirección o cancelar | Cancelar y borrar pedidos |
| Ver la entrega animada en el mapa | |

## Carpetas

```
frontend/   pantallas (cliente/, admin/), estilos y scripts (assets/)
backend/    API en Flask
database/   tablas.sql y datos.sql
```

## Cómo correrlo en tu computador

1. Instala **Python** y **MySQL Community Server**.
2. En la carpeta `backend`, copia `.env.example` como `.env` y escribe tu clave de MySQL
   (`DB_PASSWORD`) y una `JWT_SECRET` inventada.
3. Abre una terminal en la carpeta `backend` y ejecuta:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python crear_bd.py
python crear_admin.py
python app.py
```

   - `crear_bd.py` crea las tablas y carga los 32 productos del menú.
   - `crear_admin.py` te pide el nombre, correo y contraseña del administrador.
   - `app.py` deja la API corriendo en `http://127.0.0.1:5000`.

4. Abre la carpeta del proyecto en VS Code y usa **Live Server** sobre `frontend/index.html`
   (corre en el puerto 5500).

El administrador entra por `frontend/admin/login_admin.html`; los clientes se registran
desde `frontend/cliente/registro.html`.

## Cómo probar la entrega animada

1. Como cliente: agrega productos al carrito, elige **Domicilio**, escribe una dirección
   como `Cra 5 #12-34` y confirma.
2. Como administrador: en el tablero pasa el pedido a **Preparar**, luego **Marcar listo**,
   elige un repartidor y pulsa **Despachar**.
3. Como cliente: en **Pedidos → Ver seguimiento** la personita recorre el mapa durante
   60 segundos y el pedido queda **Entregado**.

## Publicarlo gratis

- **Base de datos:** TiDB Cloud Starter (compatible con MySQL, sin tarjeta).
  En `.env` se usa `DB_PORT=4000` y `DB_SSL=1`.
- **Backend:** un proyecto de Vercel con la carpeta raíz `backend`. Las variables de `.env.example`
  se escriben en la configuración del proyecto (`FRONTEND_URL` con la dirección del frontend).
- **Frontend:** otro proyecto de Vercel con la carpeta raíz `frontend`. Antes, en
  `frontend/assets/api.js`, se cambia `URL-DEL-BACKEND` por la dirección del backend.

## Seguridad

- Las contraseñas nunca se guardan: solo su hash.
- Las consultas SQL usan parámetros.
- El backend revisa el rol en cada ruta y calcula los totales con los precios de la base de datos.
- Un cliente solo puede ver y cancelar sus propios pedidos.
- Los datos y las claves van en `.env`, que no se sube a Git.
