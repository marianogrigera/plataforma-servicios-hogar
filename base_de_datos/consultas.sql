-- 1. Profesionales con sus rubros y zona
SELECT u.nombre, p.zona, r.nombre AS rubro
FROM perfiles_profesionales p
JOIN usuarios u ON u.id = p.usuario_id
JOIN profesional_rubro pr ON pr.profesional_id = p.id
JOIN rubros r ON r.id = pr.rubro_id;

-- 2. Profesionales de plomería con membresía vigente
SELECT u.nombre, p.zona, p.telefono
FROM perfiles_profesionales p
JOIN usuarios u ON u.id = p.usuario_id
JOIN profesional_rubro pr ON pr.profesional_id = p.id
JOIN rubros r ON r.id = pr.rubro_id
JOIN membresias m ON m.profesional_id = p.id
WHERE r.nombre = 'Plomería'
  AND m.estado = 'activa'
  AND m.fecha_vencimiento > SYSDATETIME();

-- 3. Promedio de reseñas por profesional (solo los que tienen reseñas)
SELECT u.nombre,
       AVG(CAST(r.puntuacion AS DECIMAL(3,2))) AS promedio,
       COUNT(*) AS cantidad
FROM resenas r
JOIN solicitudes s ON s.id = r.solicitud_id
JOIN perfiles_profesionales p ON p.id = s.profesional_id
JOIN usuarios u ON u.id = p.usuario_id
GROUP BY u.nombre;

-- 4. Promedio de reseñas de TODOS los profesionales (incluye los que no tienen)
SELECT u.nombre,
       AVG(CAST(r.puntuacion AS DECIMAL(3,2))) AS promedio,
       COUNT(r.id) AS cantidad
FROM perfiles_profesionales p
JOIN usuarios u ON u.id = p.usuario_id
LEFT JOIN solicitudes s ON s.profesional_id = p.id
LEFT JOIN resenas r ON r.solicitud_id = s.id
GROUP BY u.nombre;

-- 5. Búsqueda completa del cliente: rubro + zona + membresía vigente + promedio
SELECT u.nombre, p.zona,
       AVG(CAST(rs.puntuacion AS DECIMAL(3,2))) AS promedio,
       COUNT(rs.id) AS cantidad_resenas
FROM perfiles_profesionales p
JOIN usuarios u ON u.id = p.usuario_id
JOIN profesional_rubro pr ON pr.profesional_id = p.id
JOIN rubros r ON r.id = pr.rubro_id
JOIN membresias m ON m.profesional_id = p.id
LEFT JOIN solicitudes s ON s.profesional_id = p.id
LEFT JOIN resenas rs ON rs.solicitud_id = s.id
WHERE r.nombre = 'Plomería'
  AND p.zona = 'Palermo'
  AND m.estado = 'activa'
  AND m.fecha_vencimiento > SYSDATETIME()
GROUP BY u.nombre, p.zona
ORDER BY promedio DESC;

-- 6. Solicitudes pendientes de un profesional (perfil id 2)
SELECT u.nombre AS cliente, s.descripcion, s.direccion, s.fecha_creacion
FROM solicitudes s
JOIN usuarios u ON u.id = s.cliente_id
WHERE s.profesional_id = 2
  AND s.estado = 'pendiente'
ORDER BY s.fecha_creacion;

-- 7. Historial de solicitudes de un cliente (usuario id 3)
SELECT s.id, up.nombre AS profesional, r.nombre AS rubro, s.estado, s.fecha_creacion
FROM solicitudes s
JOIN perfiles_profesionales p ON p.id = s.profesional_id
JOIN usuarios up ON up.id = p.usuario_id
JOIN rubros r ON r.id = s.rubro_id
WHERE s.cliente_id = 3
ORDER BY s.fecha_creacion DESC;

-- 8. Cantidad de solicitudes por estado
SELECT estado, COUNT(*) AS cantidad
FROM solicitudes
GROUP BY estado
ORDER BY cantidad DESC;

-- 9. Membresías que vencen en los próximos 30 días
SELECT u.nombre, m.fecha_vencimiento
FROM membresias m
JOIN perfiles_profesionales p ON p.id = m.profesional_id
JOIN usuarios u ON u.id = p.usuario_id
WHERE m.estado = 'activa'
  AND m.fecha_vencimiento BETWEEN SYSDATETIME() AND DATEADD(DAY, 30, SYSDATETIME());

-- 10. Marcar como vencidas las membresías que ya pasaron de fecha
UPDATE membresias
SET estado = 'vencida'
WHERE estado = 'activa'
  AND fecha_vencimiento <= SYSDATETIME();