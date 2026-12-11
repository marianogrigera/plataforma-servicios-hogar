from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

from database import obtener_conexion
from security import encriptar, verificar, crear_token, usuario_actual, exigir_rol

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


class RegistroEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    rol: Literal["cliente", "profesional"]


class LoginEntrada(BaseModel):
    email: EmailStr
    password: str


@app.post("/registro", status_code=201)
def registrar(datos: RegistroEntrada):
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT 1 FROM usuarios WHERE email = ?", datos.email)
        if cursor.fetchone():
            raise HTTPException(status_code=409, detail="El email ya está registrado")

        cursor.execute(
            """INSERT INTO usuarios (nombre, email, password_hash, rol)
               OUTPUT INSERTED.id
               VALUES (?, ?, ?, ?)""",
            datos.nombre, datos.email, encriptar(datos.password), datos.rol,
        )
        nuevo_id = cursor.fetchone()[0]
        conexion.commit()
    return {"id": nuevo_id, "nombre": datos.nombre, "rol": datos.rol}


@app.post("/login")
def login(datos: LoginEntrada):
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT id, password_hash, rol FROM usuarios WHERE email = ?",
            datos.email,
        )
        fila = cursor.fetchone()

    if fila is None or not verificar(datos.password, fila.password_hash):
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")

    return {"access_token": crear_token(fila.id, fila.rol), "token_type": "bearer", "rol": fila.rol}


@app.get("/me")
def quien_soy(usuario: dict = Depends(usuario_actual)):
    return usuario


@app.get("/solo-profesionales")
def prueba_rol(usuario: dict = Depends(exigir_rol("profesional"))):
    return {"mensaje": "Entraste como profesional", "usuario": usuario}