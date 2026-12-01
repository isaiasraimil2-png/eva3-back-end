"""
Rutas URL de la aplicación herramientas.
Incluye:
- Vistas web tradicionales con templates HTML/Bootstrap (Evaluación 3)
- API REST con Django REST Framework para Frontend desacoplado y microservicios (Evaluación 4)
"""
from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from . import views
from . import api_views

# Configuración del Router DRF para la API REST
router = DefaultRouter()
router.register(r'herramientas', api_views.HerramientaViewSet, basename='api-herramientas')
router.register(r'contratistas', api_views.ContratistaViewSet, basename='api-contratistas')
router.register(r'prestamos', api_views.PrestamoViewSet, basename='api-prestamos')

urlpatterns = [
    # ==============================================================
    # RUTAS DE API REST (EVALUACIÓN 4 - DESACOPLAMIENTO / MICROSERVICIOS)
    # ==============================================================
    path('api/', include(router.urls)),
    path('api/dashboard/stats/', api_views.DashboardStatsAPIView.as_view(), name='api-dashboard-stats'),
    path('api/backup/trigger/', api_views.BackupTriggerAPIView.as_view(), name='api-backup-trigger'),

    # ==============================================================
    # VISTAS WEB TRADICIONALES CON TEMPLATES (EVALUACIÓN 3)
    # ==============================================================
    # Vista pública
    path('', views.inicio, name='inicio'),
    path('equipos/', views.equipos_publicos, name='equipos_publicos'),

    # Inventario interno
    path('catalogo/', views.catalogo, name='catalogo'),
    path('agregar/', views.agregar_herramienta, name='agregar_herramienta'),
    path('editar/<int:id>/', views.editar_herramienta, name='editar_herramienta'),
    path('eliminar/<int:id>/', views.eliminar_herramienta, name='eliminar_herramienta'),

    # Préstamos y devoluciones
    path('prestamos/', views.prestamos, name='prestamos'),
    path('prestamo/devolver/<int:id>/', views.devolver_prestamo, name='devolver_prestamo'),

    # Contratistas
    path('contratistas/', views.contratistas, name='contratistas'),
    path('contratista/eliminar/<int:id>/', views.eliminar_contratista, name='eliminar_contratista'),
    path('contratista/moroso/<int:id>/', views.toggle_moroso, name='toggle_moroso'),

    # Autenticación
    path('login/', auth_views.LoginView.as_view(template_name='herramientas/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='inicio'), name='logout'),
]
