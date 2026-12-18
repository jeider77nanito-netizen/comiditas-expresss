/* =====================================================================
   COMIDITAS EXPRESS — api.js
   Conexión con el backend (Flask): sesión, token y llamadas fetch.
   ===================================================================== */

// En el computador usa el backend local; desplegado usa el de Vercel
const EN_LOCAL = location.hostname === "localhost" || location.hostname === "127.0.0.1" || location.hostname === "";
const API_URL = EN_LOCAL ? "http://127.0.0.1:5000/api" : `${location.origin}/api`;

/* ---------- Sesión (se guarda en el navegador) ---------- */
function guardarSesion(token, usuario) {
  localStorage.setItem("ce_token", token);
  localStorage.setItem("ce_usuario", JSON.stringify(usuario));
}

function obtenerUsuario() {
  try { return JSON.parse(localStorage.getItem("ce_usuario")); }
  catch (e) { return null; }
}

function paginaLogin() {
  // Cada carpeta tiene su propia pantalla de inicio de sesión
  return location.pathname.includes("/admin/") ? "login_admin.html" : "login.html";
}

function cerrarSesion() {
  localStorage.removeItem("ce_token");
  localStorage.removeItem("ce_usuario");
  location.href = paginaLogin();
}

// Se llama al inicio de las pantallas protegidas: "cliente" o "admin"
function exigirSesion(rol) {
  const usuario = obtenerUsuario();
  if (!usuario || !localStorage.getItem("ce_token") || usuario.rol !== rol) {
    location.href = paginaLogin();
    return null;
  }
  return usuario;
}

/* ---------- Llamadas a la API ---------- */
async function llamarApi(ruta, metodo = "GET", datos = null) {
  const opciones = { method: metodo, headers: { "Content-Type": "application/json" } };
  const token = localStorage.getItem("ce_token");
  if (token) opciones.headers["Authorization"] = "Bearer " + token;
  if (datos) opciones.body = JSON.stringify(datos);

  let respuesta;
  try {
    respuesta = await fetch(API_URL + ruta, opciones);
  } catch (e) {
    throw new Error("No se pudo conectar con el servidor. ¿Está encendido el backend?");
  }

  const resultado = await respuesta.json().catch(() => ({}));
  // Un 401 en el login solo significa "contraseña incorrecta": no se cierra la sesión
  const esLogin = ruta === "/login" || ruta === "/registro";
  if (respuesta.status === 401 && token && !esLogin) {
    // El token venció o no sirve: se cierra la sesión
    cerrarSesion();
  }
  if (!respuesta.ok) throw new Error(resultado.error || "Ocurrió un error");
  return resultado;
}

/* ---------- Seguridad: texto de usuarios dentro de innerHTML ---------- */
function limpiar(texto) {
  return String(texto === null || texto === undefined ? "" : texto)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
