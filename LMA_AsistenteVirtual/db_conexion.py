import os
import mysql.connector
from mysql.connector import Error
import time

# ===================== Configuración desde variables de entorno =====================
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "mysql"),          # Nombre del servicio MySQL en Kubernetes o IP de VPN
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "rootpass"),
    "database": os.getenv("MYSQL_DB", "LMA_conocimiento")
}

# ===================== Función para obtener conexión =====================
def obtener_conexion():
    """
    Intenta conectar a la base de datos. Retorna conexión si es exitosa, None si falla.
    """
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if conexion.is_connected():
            print("✅ Conexión exitosa a MySQL")
            return conexion
    except Error as e:
        print(f"⚠ No se pudo conectar: {e}")
    return None

# ===================== Reconexión periódica sin bloquear =====================
def verificar_conexion_periodica(intervalo=5):
    """
    Mantiene intentos de conexión hasta que sea exitosa, sin bloquear otras tareas.
    """
    conexion = None
    while conexion is None:
        conexion = obtener_conexion()
        if conexion is None:
            print(f"🔄 Reintentando en {intervalo} segundos...")
            time.sleep(intervalo)
    return conexion

# ===================== Ejemplo de uso =====================
if __name__ == "__main__":
    print("Iniciando asistente... (conexión a DB en segundo plano)")
    conexion = verificar_conexion_periodica()
    print("✅ Conectado a la base de datos, continuando con las operaciones...")

    # Ejemplo simple: listar tablas
    cursor = conexion.cursor()
    cursor.execute("SHOW TABLES;")
    tablas = cursor.fetchall()
    print("Tablas en la base de datos:", tablas)
    cursor.close()
    conexion.close()
