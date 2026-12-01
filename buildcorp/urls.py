from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
"""
URLs raíz del proyecto BuildCorp.
Conecta el panel admin, la documentación OpenAPI/Swagger y delega el resto a herramientas.
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # Autenticación JWT (Evaluación 4 - P4)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Panel de administración de Django (solo superusuarios)
    path('admin/', admin.site.urls),

    # Documentación interactiva de la API REST (Swagger & Redoc)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # Todas las rutas de la aplicación herramientas
    path('', include('herramientas.urls')),
]
