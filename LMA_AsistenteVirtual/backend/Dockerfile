# ===========================
# Dockerfile para Backend
# ===========================

# Imagen base de Python
FROM python:3.12-slim

# Carpeta de trabajo dentro del contenedor
WORKDIR /app

# Copiamos requirements y los instalamos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos todo el backend
COPY . .

# Exponemos el puerto donde corre tu backend
EXPOSE 5000

# CMD para ejecutar tu backend (ajusta si tu archivo principal es otro)
CMD ["python", "monitor.py"]
