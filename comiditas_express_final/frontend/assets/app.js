/* =====================================================================
   COMIDITAS EXPRESS — app.js
   Lógica compartida de interfaz: carrito (localStorage), badge del
   carrito y resaltado del ítem activo en la barra de navegación.
   ===================================================================== */

const CART_KEY = "ce_cart_v2";
// Categorías del menú (la primera, "Todos", solo sirve para los filtros)
const CATEGORIAS = ["Todos", "Hamburguesas", "Combos", "Perros y Más", "Acompañantes", "Bebidas", "Postres"];

function getCart() {
  try { return JSON.parse(localStorage.getItem(CART_KEY)) || []; }
  catch (e) { return []; }
}

function saveCart(cart) {
  localStorage.setItem(CART_KEY, JSON.stringify(cart));
}

function cartCount(cart) {
  return cart.reduce((sum, i) => sum + i.qty, 0);
}

function cartTotal(cart) {
  return cart.reduce((sum, i) => sum + i.qty * i.price, 0);
}

function formatCOP(n) {
  return "$" + Math.round(n).toLocaleString("es-CO");
}

function addToCart(item) {
  const cart = getCart();
  const existing = cart.find((i) => i.id === item.id);
  if (existing) existing.qty += item.qty || 1;
  else cart.push(Object.assign({}, item, { qty: item.qty || 1 }));
  saveCart(cart);
  updateBadge(true);
  showToast(`${item.name} agregado al carrito`);
}

function changeQty(id, delta) {
  const cart = getCart();
  const item = cart.find((i) => i.id === id);
  if (!item) return;
  item.qty += delta;
  const newCart = item.qty <= 0 ? cart.filter((i) => i.id !== id) : cart;
  saveCart(newCart);
  updateBadge();
  if (typeof renderCart === "function") renderCart();
}

function updateBadge(bump) {
  const badge = document.getElementById("cart-badge");
  if (!badge) return;
  const count = cartCount(getCart());
  badge.textContent = count;
  badge.classList.toggle("hidden", count === 0);
  if (bump) {
    badge.classList.add("bump");
    setTimeout(() => badge.classList.remove("bump"), 180);
  }
}

function showToast(msg) {
  let toast = document.querySelector(".toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.className = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = msg;
  toast.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => toast.classList.remove("show"), 1600);
}

// Resalta automáticamente el ítem de navegación correspondiente a la página actual
function markActiveNav() {
  const file = location.pathname.split("/").pop();
  document.querySelectorAll("[data-nav]").forEach((el) => {
    el.classList.toggle("active", el.getAttribute("data-nav") === file);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  updateBadge();
  markActiveNav();
});


/* Verifica que la dirección tenga formato colombiano: vía + número + # + placa (ej. Cra 5 #12-34).
   OJO: valida el FORMATO, no que la dirección exista en el mapa. */
function verifyAddr(d) {
  return /^(cra|carrera|kr|cl|calle|av|avenida|diag|diagonal|tv|transv|transversal|circular)\.?\s*\d+\s*[a-z]?(\s*bis)?(\s*(sur|norte|este|oeste))?\s*#\s*\d+\s*[a-z]?\s*-\s*\d+(\s*(sur|norte|este|oeste))?$/i.test((d || "").trim());
}
