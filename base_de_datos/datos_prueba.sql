USE plomeros_db;
GO

INSERT INTO rubros (nombre)
VALUES ('Plomería'), ('Albañilería'), ('Electricidad'), ('Pintura'), ('Gasista');

INSERT INTO usuarios (nombre, email, password_hash, rol)
VALUES
('Juan Pérez', 'juan@mail.com', 'hash_falso_1', 'profesional'),
('María Gómez', 'maria@mail.com', 'hash_falso_2', 'profesional'),
('Carlos Ruiz', 'carlos@mail.com', 'hash_falso_3', 'cliente');

INSERT INTO usuarios (nombre, email, password_hash, rol)
VALUES
('Pedro Sosa', 'pedro@mail.com', 'hash_falso_4', 'profesional'),
('Lucía Fernández', 'lucia@mail.com', 'hash_falso_5', 'profesional'),
('Ana Torres', 'ana@mail.com', 'hash_falso_6', 'cliente'),
('Diego Molina', 'diego@mail.com', 'hash_falso_7', 'cliente');

INSERT INTO perfiles_profesionales (usuario_id, descripcion, zona, telefono)
VALUES
(1, 'Plomero matriculado con 10 años de experiencia', 'Palermo', '1155550001'),
(2, 'Electricista y gasista, atención de urgencias', 'Caballito', '1155550002'),
(4, 'Albañil y pintor, trabajos de refacción', 'Belgrano', '1155550003'),
(5, 'Pintora de interiores y exteriores', 'Palermo', '1155550004');

INSERT INTO profesional_rubro (profesional_id, rubro_id)
VALUES
(1, 1),  -- Juan: Plomería
(1, 5),  -- Juan: Gasista
(2, 3),  -- María: Electricidad
(2, 5),  -- María: Gasista
(3, 2),  -- Pedro: Albañilería
(3, 4),  -- Pedro: Pintura
(4, 4);  -- Lucía: Pintura

INSERT INTO membresias (profesional_id, fecha_inicio, fecha_vencimiento, estado)
VALUES
(1, '2026-11-15', '2026-12-15', 'activa'),
(2, '2026-11-10', '2027-01-10', 'activa'),
(3, '2026-09-01', '2026-10-01', 'vencida'),
(4, '2026-11-20', '2026-12-20', 'activa');

INSERT INTO solicitudes (cliente_id, profesional_id, rubro_id, descripcion, direccion, estado)
VALUES
(3, 1, 1, 'Pierde agua la canilla de la cocina', 'Av. Santa Fe 3200', 'finalizada'),
(6, 1, 5, 'Revisión de instalación de gas', 'Thames 1500', 'finalizada'),
(7, 2, 3, 'Cambiar tablero eléctrico', 'Av. Rivadavia 5100', 'pendiente'),
(3, 3, 4, 'Pintar living y dormitorio', 'Cabildo 2300', 'aceptada'),
(6, 4, 4, 'Pintura de fachada', 'Honduras 4800', 'rechazada');

INSERT INTO resenas (solicitud_id, puntuacion, comentario)
VALUES
(1, 5, 'Excelente trabajo, muy puntual'),
(2, 4, 'Todo bien, dejó prolijo el lugar');
