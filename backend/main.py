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

class PerfilEntrada(BaseModel):
    zona: str = Field(min_length=2, max_length=50)
    descripcion: str | None = Field(default=None, max_length=500)
    telefono: str | None = Field(default=None, max_length=20)
    rubros: list[int] = Field(min_length=1)


def guardar_rubros(cursor, perfil_id: int, rubros: list[int]):
    ids = list(set(rubros))
    marcadores = ",".join("?" * len(ids))
    cursor.execute(f"SELECT COUNT(*) FROM rubros WHERE id IN ({marcadores})", ids)
    if cursor.fetchone()[0] != len(ids):
        raise HTTPException(status_code=400, detail="Alguno de los rubros no existe")

    cursor.execute("DELETE FROM profesional_rubro WHERE profesional_id = ?", perfil_id)
    for rubro_id in ids:
        cursor.execute(
            "INSERT INTO profesional_rubro (profesional_id, rubro_id) VALUES (?, ?)",
            perfil_id, rubro_id,
        )


@app.post("/mi-perfil", status_code=201)
def crear_perfil(datos: PerfilEntrada, usuario: dict = Depends(exigir_rol("profesional"))):
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT 1 FROM perfiles_profesionales WHERE usuario_id = ?", usuario["id"])
        if cursor.fetchone():
            raise HTTPException(status_code=409, detail="Ya tenés un perfil creado")

        cursor.execute(
            """INSERT INTO perfiles_profesionales (usuario_id, descripcion, zona, telefono)
               OUTPUT INSERTED.id
               VALUES (?, ?, ?, ?)""",
            usuario["id"], datos.descripcion, datos.zona, datos.telefono,
        )
        perfil_id = cursor.fetchone()[0]
        guardar_rubros(cursor, perfil_id, datos.rubros)
        conexion.commit()
    return {"id": perfil_id}


@app.get("/mi-perfil")
def ver_perfil(usuario: dict = Depends(exigir_rol("profesional"))):
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT id, zona, descripcion, telefono FROM perfiles_profesionales WHERE usuario_id = ?",
            usuario["id"],
        )
        perfil = cursor.fetchone()
        if perfil is None:
            raise HTTPException(status_code=404, detail="Todavía no creaste tu perfil")

        cursor.execute(
            """SELECT r.id, r.nombre
               FROM profesional_rubro pr
               JOIN rubros r ON r.id = pr.rubro_id
               WHERE pr.profesional_id = ?""",
            perfil.id,
        )
        rubros = [{"id": f.id, "nombre": f.nombre} for f in cursor.fetchall()]

    return {
        "id": perfil.id,
        "zona": perfil.zona,
        "descripcion": perfil.descripcion,
        "telefono": perfil.telefono,
        "rubros": rubros,
    }


@app.put("/mi-perfil")
def editar_perfil(datos: PerfilEntrada, usuario: dict = Depends(exigir_rol("profesional"))):
    with obtener_conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT id FROM perfiles_profesionales WHERE usuario_id = ?", usuario["id"])
        perfil = cursor.fetchone()
        if perfil is None:
            raise HTTPException(status_code=404, detail="Todavía no creaste tu perfil")

        cursor.execute(
            "UPDATE perfiles_profesionales SET descripcion = ?, zona = ?, telefono = ? WHERE id = ?",
            datos.descripcion, datos.zona, datos.telefono, perfil.id,
        )
        guardar_rubros(cursor, perfil.id, datos.rubros)
        conexion.commit()
    return {"mensaje": "Perfil actualizado"}