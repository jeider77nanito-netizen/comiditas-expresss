/* =====================================================================
   COMIDITAS EXPRESS — mapa.js
   Animación de la entrega: una personita recorre un mapa ficticio.
   No usa GPS ni mapas reales: todo es un dibujo SVG.
   ===================================================================== */

// Puntos por donde pasa la persona (coordenadas del dibujo SVG, ancho 390 x alto 290)
const RUTA = [[70, 190], [190, 190], [190, 130], [310, 130], [310, 70]];

let viaje = null;        // { inicio, duracion } mientras la persona va en camino
let moviendo = false;    // true si el ciclo de animación está corriendo

// Largo total de la ruta (suma de cada tramo)
function largoDeRuta() {
  let largo = 0;
  for (let i = 1; i < RUTA.length; i++) {
    largo += Math.abs(RUTA[i][0] - RUTA[i - 1][0]) + Math.abs(RUTA[i][1] - RUTA[i - 1][1]);
  }
  return largo;
}

// Dado un progreso entre 0 (restaurante) y 1 (casa), devuelve el punto [x, y] de la ruta
function puntoEnRuta(progreso) {
  let falta = progreso * largoDeRuta();
  for (let i = 1; i < RUTA.length; i++) {
    const ax = RUTA[i - 1][0], ay = RUTA[i - 1][1];
    const bx = RUTA[i][0], by = RUTA[i][1];
    const tramo = Math.abs(bx - ax) + Math.abs(by - ay);
    if (falta <= tramo) {
      const parte = tramo === 0 ? 0 : falta / tramo;
      return [ax + (bx - ax) * parte, ay + (by - ay) * parte];
    }
    falta -= tramo;
  }
  return RUTA[RUTA.length - 1];
}

// Coloca a la persona en el mapa. "salto" es un pequeño rebote al caminar
function ponerPersona(progreso, salto) {
  const punto = puntoEnRuta(progreso);
  document.getElementById("persona").setAttribute("transform", "translate(" + punto[0] + "," + (punto[1] - salto) + ")");
}

// Se llama cuando el pedido está en camino. "segundos" es lo que ya lleva viajando
// (lo calcula el servidor, así al recargar la página no se reinicia el viaje)
function empezarViaje(segundos, duracion) {
  const inicio = performance.now() - segundos * 1000;
  // Si ya va casi igual de avanzado, no se toca para que no pegue saltos
  if (viaje && Math.abs(viaje.inicio - inicio) < 2000) return;
  viaje = { inicio: inicio, duracion: duracion };
  if (!moviendo) {
    moviendo = true;
    requestAnimationFrame(moverPersona);
  }
}

// Se llama cuando el pedido NO está en camino: la persona se queda quieta
function pararViaje(progreso) {
  viaje = null;
  ponerPersona(progreso, 0);
}

// Se ejecuta unas 60 veces por segundo mientras la persona camina
function moverPersona(ahora) {
  if (!viaje) {
    moviendo = false;
    return;
  }
  const segundos = (ahora - viaje.inicio) / 1000;
  const progreso = Math.min(1, segundos / viaje.duracion);
  ponerPersona(progreso, Math.abs(Math.sin(segundos * 9)) * 2.5);

  // Avisa a la página cuánto falta, para mostrarlo en pantalla
  if (typeof alAvanzar === "function") alAvanzar(Math.max(0, Math.ceil(viaje.duracion - segundos)));

  if (progreso >= 1) {
    moviendo = false;
    return;
  }
  requestAnimationFrame(moverPersona);
}
