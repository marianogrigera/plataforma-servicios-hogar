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