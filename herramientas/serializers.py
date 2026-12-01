"""
Serializadores de Django REST Framework (DRF) para BuildCorp.
Permite transformar los modelos en formato JSON para la API REST,
habilitando la arquitectura de microservicios y el consumo desde Frontend desacoplado (React/Node).
"""
from rest_framework import serializers
from .models import Herramienta, Contratista, Prestamo


class ContratistaSerializer(serializers.ModelSerializer):
    """Serializador para el modelo Contratista."""
    class Meta:
        model = Contratista
        fields = ['id', 'rut', 'nombre', 'empresa', 'telefono', 'moroso']


class HerramientaSerializer(serializers.ModelSerializer):
    """
    Serializador para el modelo Herramienta.
    Incluye propiedad calculada 'necesita_mantenimiento'.
    """
    necesita_mantenimiento = serializers.BooleanField(read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Herramienta
        fields = [
            'id', 'codigo_sku', 'nombre', 'marca', 'especificaciones',
            'precio_diario', 'estado', 'estado_display',
            'fecha_proximo_mantenimiento', 'fecha_registro', 'necesita_mantenimiento'
        ]


class PrestamoReadSerializer(serializers.ModelSerializer):
    """
    Serializador de lectura para Préstamos.
    Anida los detalles completos de Herramienta y Contratista para consumo en Frontends.
    """
    herramienta = HerramientaSerializer(read_only=True)
    contratista = ContratistaSerializer(read_only=True)
    esta_vencido = serializers.BooleanField(read_only=True)

    class Meta:
        model = Prestamo
        fields = [
            'id', 'herramienta', 'contratista', 'fecha_entrega',
            'fecha_devolucion_esperada', 'devuelto', 'firma_digital', 'esta_vencido'
        ]


class PrestamoCreateSerializer(serializers.ModelSerializer):
    """
    Serializador de escritura para Préstamos.
    Recibe los IDs de herramienta y contratista para crear el préstamo.
    """
    class Meta:
        model = Prestamo
        fields = [
            'id', 'herramienta', 'contratista', 'fecha_devolucion_esperada', 'firma_digital'
        ]

    def validate(self, data):
        """Valida que la herramienta esté disponible y el contratista no sea moroso."""
        herramienta = data.get('herramienta')
        contratista = data.get('contratista')

        if herramienta and herramienta.estado != 'disponible':
            raise serializers.ValidationError(
                f"La herramienta '{herramienta.nombre}' no está disponible (Estado actual: {herramienta.get_estado_display()})."
            )

        if contratista and contratista.moroso:
            raise serializers.ValidationError(
                f"El contratista '{contratista.nombre}' se encuentra bloqueado por morosidad."
            )

        return data

    def create(self, validated_data):
        """Crea el préstamo y cambia automáticamente el estado de la herramienta a 'en_uso'."""
        prestamo = super().create(validated_data)
        herramienta = prestamo.herramienta
        herramienta.estado = 'en_uso'
        herramienta.save()
        return prestamo
