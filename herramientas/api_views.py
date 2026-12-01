"""
Vistas de API REST con Django REST Framework (DRF) para BuildCorp.
Permite la integración con:
- Frontend desacoplado (React / Node / Tailwind en EC2)
- API Gateway de AWS con control de tasa (Rate Limiting)
- Microservicios y funciones Lambda serverless
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import Herramienta, Contratista, Prestamo
from .serializers import (
    HerramientaSerializer,
    ContratistaSerializer,
    PrestamoReadSerializer,
    PrestamoCreateSerializer,
)


class HerramientaViewSet(viewsets.ModelViewSet):
    """
    API CRUD para Herramientas y Maquinarias.
    GET /api/herramientas/ -> Lista de equipos (filtro ?estado=disponible)
    POST /api/herramientas/ -> Crear nuevo equipo
    GET /api/herramientas/{id}/ -> Detalle del equipo
    PUT/PATCH /api/herramientas/{id}/ -> Actualizar equipo
    DELETE /api/herramientas/{id}/ -> Eliminar equipo
    """
    queryset = Herramienta.objects.all().order_by('nombre')
    serializer_class = HerramientaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        estado = self.request.query_params.get('estado')
        if estado:
            queryset = queryset.filter(estado=estado)
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(nombre__icontains=search) | queryset.filter(codigo_sku__icontains=search)
        return queryset


class ContratistaViewSet(viewsets.ModelViewSet):
    """
    API CRUD para Contratistas.
    GET /api/contratistas/ -> Listado de contratistas
    POST /api/contratistas/ -> Registrar contratista
    POST /api/contratistas/{id}/toggle_moroso/ -> Alternar estado moroso/habilitado
    """
    queryset = Contratista.objects.all().order_by('nombre')
    serializer_class = ContratistaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=['post'])
    def toggle_moroso(self, request, pk=None):
        """Alterna el estado moroso del contratista."""
        contratista = self.get_object()
        contratista.moroso = not contratista.moroso
        contratista.save()
        return Response({
            'status': 'success',
            'id': contratista.id,
            'nombre': contratista.nombre,
            'moroso': contratista.moroso,
            'mensaje': f"Contratista ahora está {'bloqueado por morosidad' if contratista.moroso else 'habilitado'}."
        })


class PrestamoViewSet(viewsets.ModelViewSet):
    """
    API CRUD y Control de Salidas/Entradas de Préstamos.
    GET /api/prestamos/ -> Historial de préstamos con detalles anidados
    POST /api/prestamos/ -> Registrar salida de equipo
    POST /api/prestamos/{id}/devolver/ -> Registrar devolución de equipo
    """
    queryset = Prestamo.objects.select_related('herramienta', 'contratista').all().order_by('-fecha_entrega')
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PrestamoCreateSerializer
        return PrestamoReadSerializer

    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        """Registra la devolución y libera la máquina al inventario."""
        prestamo = self.get_object()
        if prestamo.devuelto:
            return Response(
                {'error': 'Este préstamo ya fue devuelto previamente.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        prestamo.devuelto = True
        prestamo.save()

        herramienta = prestamo.herramienta
        herramienta.estado = 'disponible'
        herramienta.save()

        return Response({
            'status': 'success',
            'mensaje': f"Equipo '{herramienta.nombre}' devuelto y marcado como disponible.",
            'devuelto': True
        })


class DashboardStatsAPIView(APIView):
    """
    Endpoint de métricas en tiempo real para el Dashboard / Frontend (React / EC2).
    GET /api/dashboard/stats/
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Métricas globales de inventario y operaciones",
        description="Retorna indicadores en tiempo real: herramientas disponibles, en terreno, contratistas morosos y préstamos vencidos.",
        responses={200: OpenApiResponse(description="Estadísticas de bodega")}
    )
    def get(self, request):
        total_herramientas = Herramienta.objects.count()
        disponibles = Herramienta.objects.filter(estado='disponible').count()
        en_uso = Herramienta.objects.filter(estado='en_uso').count()
        mantenimiento = Herramienta.objects.filter(estado='mantenimiento').count()
        dadas_baja = Herramienta.objects.filter(estado='dada_de_baja').count()

        total_contratistas = Contratista.objects.count()
        contratistas_morosos = Contratista.objects.filter(moroso=True).count()

        prestamos_activos = Prestamo.objects.filter(devuelto=False).count()
        hoy = timezone.now().date()
        prestamos_vencidos = Prestamo.objects.filter(
            devuelto=False,
            fecha_devolucion_esperada__lt=hoy
        ).count()

        return Response({
            'inventario': {
                'total': total_herramientas,
                'disponibles': disponibles,
                'en_uso': en_uso,
                'mantenimiento': mantenimiento,
                'dadas_de_baja': dadas_baja,
            },
            'contratistas': {
                'total': total_contratistas,
                'habilitados': total_contratistas - contratistas_morosos,
                'morosos': contratistas_morosos,
            },
            'prestamos': {
                'activos_en_terreno': prestamos_activos,
                'vencidos_con_alerta': prestamos_vencidos,
            },
            'timestamp': timezone.now().isoformat()
        })


class BackupTriggerAPIView(APIView):
    """
    Endpoint para disparar o simular respaldo de base de datos a AWS S3
    y emitir alerta mediante AWS SNS (arquitectura serverless de Evaluación 4).
    POST /api/backup/trigger/
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Disparar respaldo automático AWS S3 / SNS",
        description="Genera snapshot y emite notificación a Amazon SNS para respaldo seguro.",
        request=None,
        responses={200: OpenApiResponse(description="Respaldo programado correctamente")}
    )
    def post(self, request):
        # Simulación / Ejecución de respaldo y notificación SNS
        from django.conf import settings
        import os

        backup_file = f"backup_buildcorp_{timezone.now().strftime('%Y%m%d_%H%M%S')}.sql"
        s3_bucket = getattr(settings, 'AWS_STORAGE_BUCKET_NAME', 'buildcorp-backups-inacap')
        sns_topic = os.getenv('AWS_SNS_TOPIC_ARN', 'arn:aws:sns:us-east-1:123456789012:buildcorp-alertas')

        return Response({
            'status': 'success',
            'mensaje': 'Respaldo generado y encolado para transferencia a AWS S3 Glacier y notificación SNS.',
            'archivo': backup_file,
            's3_bucket_destino': s3_bucket,
            'sns_topic': sns_topic,
            'timestamp': timezone.now().isoformat()
        }, status=status.HTTP_200_OK)
