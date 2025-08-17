
from db_conexion import obtener_conexion

from main import hablar
import requests

def buscar_info_detallada(tema):
    subtemas = ["qué es", "historia", "características", "aplicaciones", "ventajas", "desventajas"]
    info_acumulada = ""

    for sub in subtemas:
        subtema_busqueda = f"{sub} {tema}".replace(" ", "_")
        url = f"https://es.wikipedia.org/api/rest_v1/page/summary/{subtema_busqueda}"
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                extracto = data.get("extract")
                if extracto and extracto not in info_acumulada:
                    info_acumulada += f"\n[{sub.capitalize()}]\n{extracto}\n"
            else:
                continue
        except Exception as e:
            print(f"Error al buscar {sub} de {tema}: {e}")
            continue

    return info_acumulada.strip() if info_acumulada else "No se encontró información suficiente."

def procesar_aprendizaje(texto):
    conexion = None
    cursor = None
    try:
        if "aprende sobre" not in texto.lower():
            hablar("Para enseñarme algo, di: aprende sobre, seguido del tema.")
            return
        
        tema = texto.lower().replace("aprende sobre", "").strip()
        if not tema:
            hablar("No entendí el tema que quieres que aprenda. Por favor, dilo nuevamente.")
            return
        
        hablar(f"Buscando información detallada sobre {tema}.")
        contenido = buscar_info_detallada(tema)

        if len(contenido) < 50:
            hablar("La información que encontré es muy limitada.")
            return

        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # Evitar duplicado: verifica si el tema ya existe
        cursor.execute("SELECT COUNT(*) FROM conocimiento WHERE tema = %s", (tema,))
        if cursor.fetchone()[0] > 0:
            hablar(f"Ya he aprendido sobre {tema} anteriormente.")
        else:
            cursor.execute(
                "INSERT INTO conocimiento (tema, contenido) VALUES (%s, %s)",
                (tema, contenido)
            )
            conexion.commit()
            hablar(f"He aprendido sobre {tema} y lo guardé en mi base de datos.")
        
    except Exception as e:
        print(f"Error en modo Aprendizaje: {e}")
        hablar("Ocurrió un error durante el aprendizaje.")
    finally:
        if cursor: cursor.close()
        if conexion: conexion.close()
