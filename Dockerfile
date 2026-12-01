# ==============================================================
# DOCKERFILE - BACKEND BUILDCORP (EVALUACIÓN 4 - INACAP)
# Arquitectura basada en Microservicios y Contenedores en AWS EC2
# ==============================================================

FROM python:3.13-slim

# Evitar escritura de archivos .pyc y habilitar logs inmediatos en consola
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instalar dependencias del sistema requeridas para PostgreSQL y compilación
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Directorio de trabajo en el contenedor
WORKDIR /app

# Copiar dependencias e instalarlas
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código fuente completo del proyecto
COPY . /app/

# Exponer el puerto del backend (8000)
EXPOSE 8000

# Script de arranque: aplica migraciones y levanta Gunicorn
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput || true && gunicorn buildcorp.wsgi:application --bind 0.0.0.0:8000 --workers 3"]
