"""
Modelos de base de datos para la aplicación BuildCorp.
Define las tablas: Contratista, Herramienta y Prestamo.
"""
from django.db import models
from django.utils import timezone


class Contratista(models.Model):
    """
    Representa a un contratista que puede arrendar equipos.
    Si está marcado como 'moroso', no puede realizar nuevos préstamos.
    """
    rut = models.CharField(max_length=12, unique=True, verbose_name="RUT")
    nombre = models.CharField(max_length=100, verbose_name="Nombre Completo")
    empresa = models.CharField(max_length=100, verbose_name="Empresa")
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name="Teléfono")
    moroso = models.BooleanField(default=False, verbose_name="¿Está moroso/bloqueado?")

    class Meta:
        verbose_name = "Contratista"
        verbose_name_plural = "Contratistas"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.empresa})"


class Herramienta(models.Model):
    """
    Representa una máquina o herramienta del inventario.
    Puede estar en distintos estados del ciclo de vida.
    """
    # Opciones de estado para la máquina
    ESTADOS = [
        ('disponible', 'Disponible'),
        ('en_uso', 'En Uso'),
        ('mantenimiento', 'Mantenimiento'),
        ('dada_de_baja', 'Dada de Baja'),
    ]

    codigo_sku = models.CharField(max_length=20, unique=True, verbose_name="Código/SKU")
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Equipo")
    marca = models.CharField(max_length=50, verbose_name="Marca")
    especificaciones = models.CharField(
        max_length=200, blank=True, null=True, verbose_name="Especificaciones Técnicas"
    )
    precio_diario = models.IntegerField(default=0, verbose_name="Precio Arriendo x Día ($)")
    estado = models.CharField(
        max_length=20, choices=ESTADOS, default='disponible', verbose_name="Estado Actual"
    )
    fecha_proximo_mantenimiento = models.DateField(
        null=True, blank=True, verbose_name="Próximo Mantenimiento"
    )
    fecha_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Registro")

    class Meta:
        verbose_name = "Herramienta / Equipo"
        verbose_name_plural = "Herramientas / Equipos"
        ordering = ['nombre']

    def __str__(self):
        return f"[{self.codigo_sku}] {self.nombre} - {self.get_estado_display()}"

    @property
    def necesita_mantenimiento(self):
        """Retorna True si la fecha de mantenimiento ya pasó o es hoy."""
        if self.fecha_proximo_mantenimiento:
            return self.fecha_proximo_mantenimiento <= timezone.now().date()
        return False


class Prestamo(models.Model):
    """
    Registra el préstamo de una herramienta a un contratista.
    Incluye firma digital y seguimiento de devolución.
    """
    # Relación con Herramienta — PROTECT evita borrar equipos con préstamos activos
    herramienta = models.ForeignKey(
        Herramienta, on_delete=models.PROTECT, verbose_name="Herramienta"
    )
    # Relación con Contratista — PROTECT evita borrar contratistas con préstamos
    contratista = models.ForeignKey(
        Contratista, on_delete=models.PROTECT, verbose_name="Contratista"
    )
    fecha_entrega = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Entrega")
    # DateField (no DateTimeField) para evitar problemas al recibir solo fecha del form
    fecha_devolucion_esperada = models.DateField(verbose_name="Fecha Devolución Esperada")
    devuelto = models.BooleanField(default=False, verbose_name="¿Devuelto?")
    firma_digital = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Firma Digital"
    )

    class Meta:
        verbose_name = "Préstamo"
        verbose_name_plural = "Préstamos"
        ordering = ['-fecha_entrega']

    def __str__(self):
        return f"Préstamo: {self.herramienta.nombre} → {self.contratista.nombre}"

    @property
    def esta_vencido(self):
        """Retorna True si ya pasó la fecha de devolución y no fue devuelto."""
        if not self.devuelto:
            return timezone.now().date() > self.fecha_devolucion_esperada
        return False
