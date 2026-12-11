from fastapi import FastAPI
from database import obtener_conexion

app = FastAPI()

@app.get("/")
def inicio():
    return {"mensaje": "API de la plataforma de servicios funcionando"}

@app.get("/rubros")
def listar_rubros():
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT id, nombre FROM rubros ORDER BY nombre")
        filas = cursor.fetchall()
    return [{"id": fila.id, "nombre": fila.nombre} for fila in filas]

@app.get("/profesionales")
def buscar_profesionales(rubro: str, zona: str | None = None):
    sql = """
        SELECT p.id, u.nombre, p.zona, p.descripcion,
               AVG(CAST(rs.puntuacion AS DECIMAL(3,2))) AS promedio,
               COUNT(rs.id) AS cantidad_resenas
        FROM perfiles_profesionales p
        JOIN usuarios u ON u.id = p.usuario_id
        JOIN profesional_rubro pr ON pr.profesional_id = p.id
        JOIN rubros r ON r.id = pr.rubro_id
        LEFT JOIN solicitudes s ON s.profesional_id = p.id
        LEFT JOIN resenas rs ON rs.solicitud_id = s.id
        WHERE r.nombre = ?
          AND EXISTS (
              SELECT 1 FROM membresias m
              WHERE m.profesional_id = p.id
                AND m.estado = 'activa'
                AND m.fecha_vencimiento > SYSDATETIME()
          )
    """
    parametros = [rubro]

    if zona:
        sql += " AND p.zona = ?"
        parametros.append(zona)

    sql += """
        GROUP BY p.id, u.nombre, p.zona, p.descripcion
        ORDER BY promedio DESC
    """

    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute(sql, parametros)
        columnas = [c[0] for c in cursor.description]
        filas = cursor.fetchall()

    resultado = []
    for fila in filas:
        item = dict(zip(columnas, fila))
        if item["promedio"] is not None:
            item["promedio"] = float(item["promedio"])
        resultado.append(item)
    return resultado