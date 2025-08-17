#!/bin/bash

# =========================================
# Script de despliegue con Minikube
# =========================================

# 1️⃣ Inicia Minikube (si no está corriendo)
echo "🔹 Iniciando Minikube..."
minikube start --driver=docker

# 2️⃣ Hacer que Minikube use su Docker interno
echo "🔹 Configurando Docker interno de Minikube..."
eval $(minikube -p minikube docker-env)

# 3️⃣ Construir imágenes del Backend y Frontend
echo "🔹 Construyendo imagen Backend..."
docker build -t backend:latest ./backend

echo "🔹 Construyendo imagen Frontend..."
docker build -t frontend:latest ./frontend

# 4️⃣ Aplicar el YAML completo
echo "🔹 Aplicando start.yaml en Kubernetes..."
kubectl apply -f start.yaml

# 5️⃣ Esperar que los pods estén Running
echo "🔹 Esperando que los pods estén listos..."
kubectl wait --for=condition=Ready pod -l app=mysql --timeout=120s
kubectl wait --for=condition=Ready pod -l app=backend --timeout=120s
kubectl wait --for=condition=Ready pod -l app=frontend --timeout=120s
kubectl wait --for=condition=Ready pod -l app=wireguard --timeout=120s

# 6️⃣ Mostrar estado de pods y servicios
echo "🔹 Estado de los pods:"
kubectl get pods

echo "🔹 Servicios y puertos:"
kubectl get svc

# 7️⃣ Obtener IP de Minikube para acceder desde otra máquina
MINIKUBE_IP=$(minikube ip)
echo "🔹 IP de Minikube: $MINIKUBE_IP"

# 8️⃣ Puertos expuestos
# Backend: puerto 5000 (ClusterIP, usar VPN o port-forward)
# Frontend: puerto 80 (expuesto via Ingress o NodePort si cambias)
echo "🔹 Para probar Backend desde otro dispositivo (usando port-forward temporal):"
echo "kubectl port-forward svc/backend 5000:5000"

echo "🔹 Para probar Frontend desde otro dispositivo:"
echo "Abre en el navegador: http://$MINIKUBE_IP:80"

# 9️⃣ Info de WireGuard VPN
echo "🔹 WireGuard VPN escuchando en puerto UDP 51820 (LoadBalancer)"
echo "Si estás usando Minikube, es posible que necesites usar port-forward o NodePort para probar desde fuera"

echo "✅ Despliegue completado"
