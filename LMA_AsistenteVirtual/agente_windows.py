from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import subprocess
import sys
from datetime import datetime

API_KEY = "lokuraSd3l0is"
proceso_main = None
tiempo_inicio = None

app = FastAPI(title="Agente Windows", version="1.0")

def auth(request: Request):
    if request.headers.get("lokuraSd3l0is") != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.post("/iniciar")
def iniciar(request: Request):
    auth(request)
    global proceso_main, tiempo_inicio
    if proceso_main and proceso_main.poll() is None:
        return {"mensaje": "Asistente ya ejecutándose"}

    ruta_main = "C:\\Users\\Luis Arana\\Desktop\\corporation\\LMA_AsistenteVirtual\\main.py"
    proceso_main = subprocess.Popen([sys.executable, ruta_main], creationflags=subprocess.CREATE_NEW_CONSOLE)
    tiempo_inicio = datetime.now()
    return {"mensaje": "Asistente iniciado"}

@app.post("/detener")
def detener(request: Request):
    auth(request)
    global proceso_main, tiempo_inicio
    if not proceso_main or proceso_main.poll() is not None:
        return {"mensaje": "Asistente no está ejecutándose"}
    proceso_main.terminate()
    proceso_main = None
    tiempo_inicio = None
    return {"mensaje": "Asistente detenido"}

@app.get("/estado")
def estado(request: Request):
    auth(request)
    if proceso_main and proceso_main.poll() is None:
        return {"estado": "ejecutando"}
    return {"estado": "detenido"}

@app.get("/tiempo-activo")
def tiempo_activo(request: Request):
    auth(request)
    if not tiempo_inicio or not (proceso_main and proceso_main.poll() is None):
        return {"tiempo": "0s"}
    diff = datetime.now() - tiempo_inicio
    h, r = divmod(diff.total_seconds(), 3600)
    m, s = divmod(r, 60)
    return {"tiempo": f"{int(h)}h {int(m)}m {int(s)}s"}
