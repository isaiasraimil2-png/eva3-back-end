"""
Migración 0004: Mejoras a los modelos del sistema BuildCorp.
- Contratista: agrega campo telefono
- Herramienta: agrega campo fecha_registro
- Prestamo: cambia fecha_devolucion_esperada de DateTimeField a DateField
"""
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('herramientas', '0003_herramienta_precio_diario'),
    ]

    operations = [
        migrations.AddField(
            model_name='contratista',
            name='telefono',
            field=models.CharField(blank=True, max_length=15, null=True, verbose_name='Teléfono'),
        ),
        migrations.AddField(
            model_name='herramienta',
            name='fecha_registro',
            field=models.DateField(auto_now_add=True, default=django.utils.timezone.now, verbose_name='Fecha de Registro'),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='prestamo',
            name='fecha_devolucion_esperada',
            field=models.DateField(verbose_name='Fecha Devolución Esperada'),
        ),
    ]
