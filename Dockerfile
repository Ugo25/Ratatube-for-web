FROM python:3.11-slim

# Instalar FFmpeg (Requisito fundamental para yt-dlp)
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# Configurar directorio de trabajo
WORKDIR /app

# Copiar dependencias e instalarlas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo el proyecto (backend y frontend)
COPY . .

# Crear carpeta de descargas con permisos
RUN mkdir -p backend/downloads && chmod 777 backend/downloads

# Posicionarnos en el backend
WORKDIR /app/backend

# Exponer el puerto
EXPOSE 10000

# Arrancar el servidor con Gunicorn (con un timeout alto para descargas pesadas)
CMD ["gunicorn", "-b", "0.0.0.0:10000", "--timeout", "300", "--workers", "2", "api:app"]
