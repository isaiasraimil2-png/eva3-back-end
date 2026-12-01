# BuildCorp - Sistema de Gestión, Arriendo y Control de Herramientas

![Django](https://img.shields.io/badge/Django-5.0+-green.svg)
![DRF](https://img.shields.io/badge/Django_REST_Framework-3.14+-red.svg)
![Swagger](https://img.shields.io/badge/OpenAPI_3.0-Swagger_UI-85EA2D.svg)
![AWS](https://img.shields.io/badge/AWS-EC2_|_RDS_|_S3_|_Lambda_|_SNS-orange.svg)
![DevSecOps](https://img.shields.io/badge/DevSecOps-GitHub_Actions-purple.svg)

Proyecto desarrollado para la asignatura **Desarrollo Backend** - INACAP.
- **Caso:** Proyecto 4 - BuildCorp (Empresas de Construcción y Obras Civiles)
- **Docente:** Marcelo Alvarado Aravena
- **Despliegue Cloud:** AWS EC2 Ubuntu Server (`BuildCorp-Server`)

---

## 📌 Acceso Rápido para Evaluación (Servidor AWS EC2)

> [!IMPORTANT]
> El proyecto se encuentra desplegado y activo en Amazon Web Services (AWS EC2) accesible públicamente:

| Recurso | Enlace Directo | Descripción |
|---|---|---|
| 🌐 **Aplicación Web (Inicio)** | [http://52.90.145.97:8000](http://52.90.145.97:8000) | Catálogo público y cotización en tiempo real |
| 📋 **Catálogo Flota (Solo lectura)** | [http://52.90.145.97:8000/equipos/](http://52.90.145.97:8000/equipos/) | Vista pública de la flota completa con estados |
| 📦 **Bodega Interna (CRUD)** | [http://52.90.145.97:8000/catalogo/](http://52.90.145.97:8000/catalogo/) | Gestión de inventario (requiere autenticación) |
| 🔄 **Control de Préstamos** | [http://52.90.145.97:8000/prestamos/](http://52.90.145.97:8000/prestamos/) | Salidas, devoluciones y control de vencimientos |
| 👥 **Gestión de Contratistas** | [http://52.90.145.97:8000/contratistas/](http://52.90.145.97:8000/contratistas/) | Registro y bloqueo/desbloqueo de morosidad |
| 📖 **Documentación Swagger UI** | [http://52.90.145.97:8000/api/docs/](http://52.90.145.97:8000/api/docs/) | Interfaz interactiva para probar los endpoints REST |
| 📑 **Documentación ReDoc** | [http://52.90.145.97:8000/api/redoc/](http://52.90.145.97:8000/api/redoc/) | Especificación técnica OpenAPI 3.0 |
| 🔌 **API REST (Browsable DRF)** | [http://52.90.145.97:8000/api/](http://52.90.145.97:8000/api/) | Navegador nativo de Django REST Framework |
| ⚙️ **Panel Django Admin** | [http://52.90.145.97:8000/admin/](http://52.90.145.97:8000/admin/) | Administración de datos con filtros y edición rápida |

### 🔑 Credenciales de Prueba para el Evaluador:
- **Usuario:** `admin` (o `isaias`)
- **Contraseña:** `admin1234`

---

## 🏛️ Arquitectura de la Solución (AWS Cloud)

```
                  ┌───────────────────────────────┐
                  │    Cliente / Navegador Web    │
                  └───────────────┬───────────────┘
                                  │
                                  ▼
                    ┌───────────────────────────┐
                    │      AWS API GATEWAY      │
                    │  (Rate Limit / Anti-DDoS) │
                    └─────────────┬─────────────┘
                                  │
            ┌─────────────────────┴─────────────────────┐
            ▼                                           ▼
┌────────────────────────┐                  ┌────────────────────────┐
│  EC2: Frontend Server  │                  │  EC2: Backend Server   │
│  (React / Templates)   │                  │  (Django DRF / Python) │
│  IP: 52.90.145.97:8000 │                  │  Swagger en /api/docs/ │
└───────────┬────────────┘                  └───────────┬────────────┘
            │                                           │
            │               ┌───────────────────────────┤
            ▼               ▼                           ▼
┌────────────────────────┐ ┌────────────────────────┐  ┌────────────────────────┐
│     AWS S3 BUCKET      │ │    AWS RDS DATABASE    │  │   AWS LAMBDA BACKUP    │
│  (Static, Media, CSS)  │ │ (PostgreSQL Persist.)  │  │ (Serverless Snapshot)  │
└────────────────────────┘ └────────────────────────┘  └───────────┬────────────┘
                                                            │           │
                                                            ▼           ▼
                                                    ┌───────────┐ ┌───────────┐
                                                    │ S3 Glacier│ │  AWS SNS  │
                                                    │ (Backups) │ │ (Alertas) │
                                                    └───────────┘ └───────────┘
```

---

## 🔌 Endpoints de la API REST (Django REST Framework)

| Método | Endpoint | Descripción | Swagger Test |
|---|---|---|---|
| `GET` | `/api/herramientas/` | Listar catálogo (soporta filtros `?estado=disponible` y `?search=...`) | ✅ Disponible |
| `POST` | `/api/herramientas/` | Crear nueva máquina o herramienta | ✅ Disponible |
| `GET` | `/api/herramientas/{id}/` | Detalle técnico del equipo | ✅ Disponible |
| `PUT / PATCH` | `/api/herramientas/{id}/` | Actualizar especificaciones o estado del equipo | ✅ Disponible |
| `DELETE` | `/api/herramientas/{id}/` | Eliminar equipo (protegido si tiene préstamos) | ✅ Disponible |
| `GET / POST` | `/api/contratistas/` | Listado y registro de contratistas de obra | ✅ Disponible |
| `POST` | `/api/contratistas/{id}/toggle_moroso/` | Alternar estado moroso / habilitado del contratista | ✅ Disponible |
| `GET / POST` | `/api/prestamos/` | Historial de préstamos y registro de salidas con firma | ✅ Disponible |
| `POST` | `/api/prestamos/{id}/devolver/` | Registrar devolución del equipo y liberarlo a disponible | ✅ Disponible |
| `GET` | `/api/dashboard/stats/` | Métricas en tiempo real (disponibles, en terreno, morosos) | ✅ Disponible |
| `POST` | `/api/backup/trigger/` | Disparo/simulación de snapshot a AWS S3 y alerta SNS | ✅ Disponible |

---

## 🛡️ Mejoras de Seguridad y Experiencia de Usuario Implementadas

1. **Protección de Llaves y Secretos:**
   - La llave SSH (`llave-buildcorp.pem`) fue retirada de la carpeta del proyecto y resguardada fuera del repositorio.
   - El archivo `.gitignore` protege claves `.pem`, archivos de entorno `.env`, bases de datos SQLite locales y artefactos temporales.
2. **Feedback Visual (Django Messages + Bootstrap 5):**
   - Sistema de alertas con autocierre y colores estandarizados (`alert-success`, `alert-danger`, `alert-warning`) en `base.html` al agregar, editar, eliminar o devolver herramientas.
3. **Estados Visuales con Badges de Bootstrap:**
   - En `catalogo.html`, `index.html`, `equipos_publicos.html` y `prestamos.html`:
     - 🟢 **Disponible:** Verde (`bg-success`)
     - 🟡 **En Terreno / En Uso:** Amarillo (`bg-warning text-dark`)
     - 🔵 **En Mantenimiento:** Cyan (`bg-info text-dark`)
     - 🔴 **Dada de Baja / Vencido / Moroso:** Rojo (`bg-danger`)
4. **Control de Acceso y Visibilidad según Sesión:**
   - Los botones de creación, edición y eliminación están condicionados por `{% if user.is_authenticated %}` en las plantillas y asegurados con el decorador `@login_required` en `views.py`.
   - La vista `/equipos/` (`equipos_publicos.html`) es de solo lectura para visitantes sin privilegios.
5. **Prevención de Errores HTTP 405 (Method Not Allowed):**
   - Todas las acciones destructivas y de cambio de estado se ejecutan mediante formularios individuales `POST` protegidos con `{% csrf_token %}`.
6. **Configuración de ALLOWED_HOSTS y CSRF_TRUSTED_ORIGINS:**
   - `buildcorp/settings.py` soporta la IP pública `52.90.145.97`, `localhost`, `127.0.0.1` y comodines de entorno, previniendo errores `DisallowedHost` y `CSRF 403 Forbidden`.

---

## ☁️ Comandos para Mantener el Servidor en AWS EC2 (Ubuntu)

### 1. Conexión SSH a la instancia EC2:
```bash
ssh -i "llave-buildcorp.pem" ubuntu@52.90.145.97
```

### 2. Actualizar repositorio y dependencias:
```bash
cd ~/eva3-back-end-main
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Conexión a PostgreSQL y Migraciones en la Nube:
Si configuras las credenciales de PostgreSQL directamente en `buildcorp/settings.py` en el servidor, oculta el cambio para que git no lo rastree ni lo filtre a GitHub:
```bash
git update-index --assume-unchanged buildcorp/settings.py
```
O utiliza el archivo `.env` en la raíz de la instancia con:
```bash
cp .env.example .env
nano .env   # Configurar DB_ENGINE=postgresql, DB_HOST, DB_NAME, DB_USER, DB_PASSWORD
```
Aplicar las migraciones a la base de datos PostgreSQL:
```bash
python3 manage.py migrate
```

### 4. Dejar corriendo Django en Segundo Plano (Sin que se caiga al cerrar la terminal):

#### Opción A: Ejecución con `nohup` (Rápida y práctica):
```bash
# Iniciar en segundo plano redirigiendo logs
nohup python3 manage.py runserver 0.0.0.0:8000 > django.log 2>&1 &

# Verificar que el proceso está activo:
ps aux | grep runserver

# Para detener el servidor si necesitas reiniciarlo:
pkill -f runserver
```

#### Opción B: Servicio de Producción con `systemd` y `gunicorn`:
```bash
sudo nano /etc/systemd/system/buildcorp.service
```
Contenido del servicio:
```ini
[Unit]
Description=Gunicorn daemon para BuildCorp Django
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/eva3-back-end-main
ExecStart=/home/ubuntu/eva3-back-end-main/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:8000 buildcorp.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```
Habilitar e iniciar el servicio:
```bash
sudo systemctl daemon-reload
sudo systemctl start buildcorp
sudo systemctl enable buildcorp
sudo systemctl status buildcorp
```

---

## 🧪 Ejecución de Pruebas Automatizadas

Para validar las reglas de negocio y restricciones del ORM:
```bash
python manage.py test herramientas
```
Resultado: **7 pruebas unitarias ejecutadas exitosamente (100% OK).**
