import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash

load_dotenv()

SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITMO = "HS256"
MINUTOS_EXPIRACION = 60

_hasher = PasswordHash.recommended()
bearer = HTTPBearer()


def encriptar(password: str) -> str:
    return _hasher.hash(password)


def verificar(password: str, password_hash: str) -> bool:
    return _hasher.verify(password, password_hash)


def crear_token(usuario_id: int, rol: str) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=MINUTOS_EXPIRACION)
    datos = {"sub": str(usuario_id), "rol": rol, "exp": expira}
    return jwt.encode(datos, SECRET_KEY, algorithm=ALGORITMO)


def usuario_actual(credenciales: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        datos = jwt.decode(credenciales.credentials, SECRET_KEY, algorithms=[ALGORITMO])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido o vencido")
    return {"id": int(datos["sub"]), "rol": datos["rol"]}


def exigir_rol(rol: str):
    def verificador(usuario: dict = Depends(usuario_actual)):
        if usuario["rol"] != rol:
            raise HTTPException(status_code=403, detail="No tenés permiso para esta acción")
        return usuario
    return verificador