"""
Pruebas unitarias automatizadas para la aplicación BuildCorp.
Cumple con los requisitos de pruebas automatizadas y DevSecOps / CI/CD (Evaluación 4).
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from .models import Herramienta, Contratista, Prestamo
from datetime import timedelta


class BuildCorpModelsTestCase(TestCase):
    """Pruebas de modelos de base de datos y reglas de negocio."""

    def setUp(self):
        # Crear datos de prueba
        self.herramienta = Herramienta.objects.create(
            codigo_sku="RETRO-01",
            nombre="Retroexcavadora Caterpillar 420F",
            marca="Caterpillar",
            especificaciones="Motor 93HP, balde 1m3",
            precio_diario=45000,
            estado="disponible"
        )
        self.contratista = Contratista.objects.create(
            rut="12345678-9",
            nombre="Juan Pérez Construcciones",
            empresa="Constructora Andina",
            telefono="+56912345678",
            moroso=False
        )

    def test_creacion_herramienta(self):
        """Verifica que la herramienta se crea con estado disponible por defecto."""
        self.assertEqual(self.herramienta.estado, "disponible")
        self.assertEqual(str(self.herramienta), "[RETRO-01] Retroexcavadora Caterpillar 420F - Disponible")

    def test_creacion_contratista(self):
        """Verifica los atributos del contratista."""
        self.assertFalse(self.contratista.moroso)
        self.assertEqual(str(self.contratista), "Juan Pérez Construcciones (Constructora Andina)")

    def test_prestamo_regla_negocio(self):
        """Verifica el registro de préstamo y cálculo de estado vencido."""
        fecha_futura = timezone.now().date() + timedelta(days=5)
        prestamo = Prestamo.objects.create(
            herramienta=self.herramienta,
            contratista=self.contratista,
            fecha_devolucion_esperada=fecha_futura,
            firma_digital="Juan Pérez - Conforme"
        )
        self.assertFalse(prestamo.devuelto)
        self.assertFalse(prestamo.esta_vencido)


class BuildCorpViewsTestCase(TestCase):
    """Pruebas de vistas web (Templates y Códigos HTTP)."""

    def setUp(self):
        self.client = Client()
        self.herramienta = Herramienta.objects.create(
            codigo_sku="TAL-01",
            nombre="Taladro Percutor Bosch",
            marca="Bosch",
            precio_diario=15000,
            estado="disponible"
        )

    def test_vista_inicio_publica(self):
        """La vista pública debe responder HTTP 200 sin requerir login."""
        response = self.client.get(reverse('inicio'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Taladro Percutor Bosch")

    def test_catalogo_requiere_login(self):
        """El catálogo interno debe redirigir (HTTP 302) a login si no hay sesión."""
        response = self.client.get(reverse('catalogo'))
        self.assertEqual(response.status_code, 302)


class BuildCorpAPITestCase(TestCase):
    """Pruebas de la API REST (Django REST Framework)."""

    def setUp(self):
        self.client = Client()
        self.herramienta = Herramienta.objects.create(
            codigo_sku="GEN-01",
            nombre="Generador Eléctrico 5kW",
            marca="Honda",
            precio_diario=30000,
            estado="disponible"
        )

    def test_api_list_herramientas(self):
        """El endpoint /api/herramientas/ debe retornar JSON con status 200."""
        response = self.client.get('/api/herramientas/')
        self.assertEqual(response.status_code, 200)

    def test_api_dashboard_stats(self):
        """El endpoint /api/dashboard/stats/ debe retornar las métricas del sistema."""
        response = self.client.get('/api/dashboard/stats/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('inventario', response.json())
        self.assertIn('contratistas', response.json())
        self.assertIn('prestamos', response.json())
