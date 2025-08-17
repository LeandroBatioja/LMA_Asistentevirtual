from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import requests
import os
from db import obtener_conexion
from comandos import obtener_comandos_por_modo

# Configuración Agente Windows
import os

# URL del agente: intenta primero variable de entorno, si no, usa valor por defecto
AGENTE_URL = os.getenv("AGENTE_URL", "http://agente-windows:8001")
AGENTE_API_KEY = os.getenv("AGENTE_API_KEY", "lokuraSd3l0is")
HEADERS = {AGENTE_API_KEY: AGENTE_API_KEY}



# Modelos
class ModoRequest(BaseModel):
    modo: str

app = FastAPI(title="API Central LMA", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- BASE DE DATOS ----
@app.get("/modo")
def obtener_modo():
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT modo FROM estado_modo ORDER BY actualizado_en DESC LIMIT 1")
        result = cursor.fetchone()
        cursor.close()
        conexion.close()
        return {"modo_actual": result["modo"] if result else "desconocido"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener modo: {e}")

@app.post("/cambiar-modo")
def cambiar_modo(modo_req: ModoRequest):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("INSERT INTO estado_modo (modo) VALUES (%s)", (modo_req.modo,))
        conexion.commit()
        cursor.close()
        conexion.close()
        return {"mensaje": "Modo cambiado", "modo_nuevo": modo_req.modo}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al cambiar modo: {e}")

@app.get("/comandos")
def obtener_comandos():
    return obtener_comandos_por_modo()

# ---- CONTROL DEL AGENTE (Windows) ----
@app.post("/control/iniciar")
def iniciar_main():
    try:
        r = requests.post(f"{AGENTE_URL}/iniciar", headers=HEADERS, timeout=10)
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"No se pudo iniciar: {e}")

@app.post("/control/detener")
def detener_main():
    try:
        r = requests.post(f"{AGENTE_URL}/detener", headers=HEADERS, timeout=10)
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"No se pudo detener: {e}")

@app.get("/control/estado")
def estado_main():
    try:
        r = requests.get(f"{AGENTE_URL}/estado", headers=HEADERS, timeout=10)
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener estado: {e}")

@app.get("/control/tiempo-activo")
def tiempo_activo():
    try:
        r = requests.get(f"{AGENTE_URL}/tiempo-activo", headers=HEADERS, timeout=10)
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener tiempo activo: {e}")
