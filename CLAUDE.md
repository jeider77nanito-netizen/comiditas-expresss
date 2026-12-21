# CLAUDE.md — Comiditas Express

Guía para trabajar en este proyecto. Responder siempre en **español**.

## Qué es

Proyecto de grado (SENA, ADSO): app de domicilios de un restaurante de comida rápida,
tipo Rappi pero de **un solo restaurante**. No es comercial.

- El cliente se registra, inicia sesión, arma el carrito, hace pedidos y ve la entrega.
- El administrador del restaurante gestiona productos y pedidos. Son los **dos CRUD** del
  proyecto; no hay más módulos (se quitaron Empleados, Insumos y Domicilios).
- La entrega es **simulada**: una personita se mueve por un mapa ficticio.
  No hay GPS, mapas reales ni pagos reales.

## Estado actual (diciembre 2026)

Todo el código de las fases 0 a 5 está escrito (frontend, backend y SQL). El prototipo
original quedó guardado en el primer commit de Git.

Ya se probó contra MySQL 8.4 local (en Docker) y en el navegador: el cliente pide, el admin
despacha, la persona llega al destino y el pedido queda `entregado`. **Falta desplegarlo.**
Usar `DB_HOST=127.0.0.1` y no `localhost` (en Windows `localhost` tarda 2 s por conexión).

| En `frontend/` | Qué hace |
|---|---|
| `cliente/` (login, registro, menú, producto, carrito, confirmación, mis pedidos, seguimiento) | Leen y escriben en la API; el carrito vive en `localStorage` hasta confirmar |
| `admin/` (login, pedidos, productos) | Tablero de pedidos por estado y CRUD de productos, con la API |
| `assets/api.js` | Sesión, token, `llamarApi()` y `limpiar()` |
| `assets/app.js` | Carrito, categorías y `verifyAddr()` |
| `assets/mapa.js` | Animación de la persona en el mapa SVG |
| `assets/styles.css` | Colores, tipografía y componentes (usar estos, no inventar otros) |
| `index.html`, `exposicion.html`, `guia_estilos.html` | Entrada, presentación y guía de estilos |

Las pantallas tienen ancho fijo (cliente 390px, admin 1080px).

## Tecnologías

| Parte | Se usa |
|---|---|
| Frontend | HTML, CSS y JavaScript puro |
| Backend | Python con **Flask** (API que responde JSON) |
| Base de datos | **MySQL** |
| Conexión a la BD | `PyMySQL`, con SQL escrito a mano |
| Contraseñas | `werkzeug.security` (viene con Flask) |
| Sesión | Token JWT con `PyJWT` |
| CORS | `flask-cors` |

Librerías de Python permitidas: `flask`, `flask-cors`, `PyMySQL`, `PyJWT`, `python-dotenv`
y `cryptography` (MySQL 8 la necesita para autenticar).

**No usar:** React, Vue, TypeScript, Bootstrap, Node para compilar, ORM (SQLAlchemy),
Docker ni otras librerías. Si hace falta otra, preguntar primero.

## Nivel del código (importante)

El código debe verse como el de un **estudiante de programación no muy avanzado**,
y el estudiante debe poder explicar cada parte en la sustentación.

- Lo más simple que funcione. Funciones normales, sin patrones de diseño ni capas extra.
- Nombres en español: `obtener_productos`, `carrito`, `total_pedido`.
- Comentarios cortos en español, solo donde ayuden a entender.
- En Python: `for` e `if` claros antes que comprensiones complicadas o decoradores raros
  (el único decorador propio permitido es el que revisa el token).
- En JS: `fetch` con `async/await`, `getElementById`, plantillas de texto. Sin clases.
- Archivos pequeños y repetir un poco antes que abstraer demasiado.
- Cambios pequeños: un módulo a la vez, probarlo antes de seguir.
- No reescribir las pantallas que ya existen; conectarlas a la API manteniendo el diseño.

Simple no significa inseguro: las reglas de seguridad de abajo se cumplen siempre.

## Estructura objetivo

```
comiditas_express/
├─ frontend/          index.html, cliente/, admin/, assets/  (se despliega en Vercel)
├─ backend/           (se despliega en Vercel como segundo proyecto)
│  ├─ app.py          crea la app Flask y registra las rutas
│  ├─ db.py           conexión a MySQL
│  ├─ auth.py         registro, login y revisión del token
│  ├─ productos.py    CRUD de productos
│  ├─ pedidos.py      CRUD de pedidos y avance de la entrega
│  ├─ crear_bd.py     ejecuta tablas.sql y datos.sql
│  ├─ crear_admin.py  crea el usuario administrador
│  ├─ requirements.txt
│  └─ .env.example
├─ database/
│  ├─ tablas.sql
│  └─ datos.sql       catálogo que hoy está en assets/app.js
├─ CLAUDE.md
└─ README.md
```

## Base de datos

- `usuarios` (id, nombre, correo único, password_hash, telefono, direccion, rol: cliente/admin)
- `productos` (id, nombre, categoria, descripcion, precio, emoji, disponible, activo)
- `pedidos` (id, usuario_id, tipo, direccion, repartidor, estado, total, fecha, hora_salida)
- `detalle_pedido` (id, pedido_id, producto_id, cantidad, precio_unitario)

"Borrar" un producto pone `activo = 0`. El repartidor es un nombre de una lista fija.
No hay pagos: el pedido se paga contra entrega.

Precios en pesos colombianos, como enteros. Domicilio: $3.000.
Estados del pedido: `pendiente` → `preparando` → `listo` → `en_camino` → `entregado`
(o `cancelado`). Los pedidos para llevar o en mesa pasan de `listo` a `entregado`.

## Reglas de seguridad

- Contraseñas solo como hash: `generate_password_hash` / `check_password_hash`.
  Nunca guardar ni devolver la contraseña. (Es *hash*, no cifrado reversible.)
- Consultas SQL **siempre con parámetros** (`%s`), nunca concatenando texto.
- El rol se revisa en el backend, no solo ocultando botones.
- El registro público solo crea clientes; el admin se crea con `crear_admin.py`.
- Un cliente solo puede ver y cancelar sus propios pedidos (cancelar solo si está `pendiente`).
- El total del pedido lo calcula el backend con los precios de la base de datos.
- Datos escritos por usuarios no van directo a `innerHTML` (usar `textContent` o limpiarlos).
- Claves y contraseñas en `.env` (nunca en el código ni en Git).

## Simulación de la entrega

- Mapa ficticio dibujado en SVG (calles, restaurante y casa). Sin Google Maps ni Leaflet.
- La personita recorre una lista fija de puntos con `requestAnimationFrame`.
- El admin pasa el pedido a `en_camino` y se guarda `hora_salida`.
- La posición se calcula con el tiempo transcurrido, así recargar la página no la reinicia.
- Duración corta para la demo (unos 60 segundos). Al cumplirse, el backend marca `entregado`.
- El seguimiento consulta el estado cada pocos segundos. No usar WebSockets.

## Despliegue (todo gratis)

| Parte | Dónde | Notas |
|---|---|---|
| Frontend | Vercel (proyecto 1, carpeta `frontend/`) | Sitio estático |
| Backend | Vercel (proyecto 2, carpeta `backend/`) | Flask funciona si `app.py` tiene `app = Flask(__name__)` |
| Base de datos | **TiDB Cloud Starter** | Compatible con MySQL, no pide tarjeta, exige conexión SSL (puerto 4000) |

- Alternativa para el backend: Render (gratis, pero se duerme a los 15 minutos sin uso
  y tarda cerca de un minuto en despertar).
- Descartados: MySQL gratis de Aiven (se apaga el 21/12/2026) y PythonAnywhere
  (las cuentas gratis nuevas ya no traen MySQL).
- En el backend de Vercel no se pueden guardar archivos en disco: todo va a la base de datos.
- Frontend y backend quedan en dominios distintos: el token va en la cabecera
  `Authorization`, no en cookies, y CORS solo permite la dirección del frontend.
- En desarrollo se usa MySQL local; en la nube, TiDB. Mantener el SQL sencillo para que
  sirva en ambos, y probar las llaves foráneas al crear las tablas en TiDB.
- Los planes gratis cambian seguido: revisarlos antes de desplegar.

Variables de entorno: `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`,
`DB_SSL`, `JWT_SECRET`, `FRONTEND_URL`.

## Cómo correrlo (cuando exista el backend)

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

El frontend se abre con la extensión Live Server de VS Code.

## Orden de trabajo

0. Respaldo en Git y carpetas (hecho).
1. `tablas.sql`, `datos.sql` y `crear_bd.py` (hecho y probado).
2. Backend base + registro e inicio de sesión (hecho y probado).
3. CRUD de productos (admin) y menú leyendo de la API (hecho y probado).
4. CRUD de pedidos: carrito del cliente, mis pedidos y tablero del admin (hecho y probado).
5. Mapa animado del seguimiento (hecho y probado).
6. Documentos (hechos) y despliegue (pendiente: cuentas de TiDB, GitHub y Vercel).

Un commit por fase.

