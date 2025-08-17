import socket

def check_port(host, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(3)  # Timeout de 3 segundos
    try:
        s.connect((host, port))
        print(f"✅ Conexión exitosa a {host}:{port}")
    except socket.error as e:
        print(f"❌ No se pudo conectar a {host}:{port} -> {e}")
    finally:
        s.close()

# Cambia la IP por la del servidor Ubuntu
server_ip = "10.0.3.15"
port = 3306  # Puerto MySQL

check_port(server_ip, port)
