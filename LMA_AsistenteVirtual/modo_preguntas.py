
from db_conexion import obtener_conexion

import requests

def obtener_respuesta(pregunta):
    from main import hablar  # Import dentro de la función para evitar import circular

    conexion = None
    cursor = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("SELECT contenido FROM conocimiento WHERE tema LIKE %s", ('%' + pregunta + '%',))
        resultado = cursor.fetchone()

        if resultado:
            return resultado[0]
        else:
            hablar("No tengo esa información, intentaré buscarla en internet.")
            respuesta = buscar_internet(pregunta)
            return respuesta if respuesta else "Lo siento, no encontré respuesta."
    except Exception as e:
        print(f"Error en modo preguntas: {e}")
        return "Hubo un problema al buscar la respuesta."
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

def buscar_internet(consulta):
    try:
        url = f"https://es.wikipedia.org/api/rest_v1/page/summary/{consulta.replace(' ', '%20')}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            return data.get("extract", "No encontré información.")
        else:
            return "No encontré información."
    except Exception as e:
        print(f"Error buscando en internet: {e}")
        return "Error al buscar en internet."
