-- Tablas de Comiditas Express
-- Se ejecuta con: python crear_bd.py (desde la carpeta backend)
-- OJO: borra las tablas si ya existen.

DROP TABLE IF EXISTS detalle_pedido;
DROP TABLE IF EXISTS pedidos;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS usuarios;

CREATE TABLE usuarios (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  correo VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,   -- nunca se guarda la contrasena, solo su hash
  telefono VARCHAR(20),
  direccion VARCHAR(150),
  rol VARCHAR(10) NOT NULL DEFAULT 'cliente'   -- 'cliente' o 'admin'
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE productos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  categoria VARCHAR(30) NOT NULL,
  descripcion VARCHAR(255),
  precio INT NOT NULL,                   -- pesos colombianos
  emoji VARCHAR(10),
  disponible TINYINT(1) NOT NULL DEFAULT 1,   -- 0 = agotado
  activo TINYINT(1) NOT NULL DEFAULT 1        -- 0 = borrado del menu
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE pedidos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT NOT NULL,
  tipo VARCHAR(10) NOT NULL,             -- 'domicilio', 'llevar' o 'mesa'
  direccion VARCHAR(150),
  repartidor VARCHAR(50),
  estado VARCHAR(15) NOT NULL DEFAULT 'pendiente',
  total INT NOT NULL,
  fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  hora_salida DATETIME NULL,             -- cuando el pedido sale en camino (hora UTC)
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
) DEFAULT CHARSET=utf8mb4;

CREATE TABLE detalle_pedido (
  id INT AUTO_INCREMENT PRIMARY KEY,
  pedido_id INT NOT NULL,
  producto_id INT NOT NULL,
  cantidad INT NOT NULL,
  precio_unitario INT NOT NULL,          -- precio del producto al momento de pedir
  FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
  FOREIGN KEY (producto_id) REFERENCES productos(id)
) DEFAULT CHARSET=utf8mb4;
