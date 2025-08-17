import mysql.connector
from mysql.connector import Error
import os

def obtener_conexion():
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "mysql"),  # nombre del Service de MySQL en K8S
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", "rootpass"),
            database=os.getenv("MYSQL_DB", "LMA_conocimiento")
        )
        if conexion.is_connected():
            return conexion
        else:
            print("Error: No se pudo conectar a la base de datos")
            return None
    except Error as e:
        print(f"Error al conectar con la base de datos: {e}")
        return None
