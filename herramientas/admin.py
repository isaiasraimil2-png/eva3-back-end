"""
Registro de modelos en el panel de administración de Django.
Permite gestionar Herramientas, Contratistas y Préstamos desde /admin/
"""
from django.contrib import admin
from .models import Herramienta, Contratista, Prestamo


@admin.register(Herramienta)
class HerramientaAdmin(admin.ModelAdmin):
    """Configuración del panel admin para el modelo Herramienta."""
    # Columnas visibles en el listado
    list_display = ('codigo_sku', 'nombre', 'marca', 'estado', 'precio_diario', 'fecha_proximo_mantenimiento')
    # Filtros en el panel derecho
    list_filter = ('estado', 'marca')
    # Campos por los que se puede buscar
    search_fields = ('codigo_sku', 'nombre', 'marca')
    # Ordenar por nombre por defecto
    ordering = ('nombre',)
    # Permite editar el estado directamente desde el listado
    list_editable = ('estado',)


@admin.register(Contratista)
class ContratistaAdmin(admin.ModelAdmin):
    """Configuración del panel admin para el modelo Contratista."""
    list_display = ('rut', 'nombre', 'empresa', 'moroso')
    list_filter = ('moroso',)
    search_fields = ('rut', 'nombre', 'empresa')
    ordering = ('nombre',)
    # Permite marcar/desmarcar moroso directamente desde el listado
    list_editable = ('moroso',)


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    """Configuración del panel admin para el modelo Prestamo."""
    list_display = ('herramienta', 'contratista', 'fecha_entrega', 'fecha_devolucion_esperada', 'devuelto')
    list_filter = ('devuelto',)
    search_fields = ('herramienta__nombre', 'contratista__nombre')
    ordering = ('-fecha_entrega',)
    # Solo lectura para campos calculados automáticamente
    readonly_fields = ('fecha_entrega',)
