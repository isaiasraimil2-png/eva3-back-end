"""
Vistas de la aplicación BuildCorp.
Contiene toda la lógica de negocio: catálogo, préstamos, contratistas.
Cada vista recibe una petición HTTP y retorna una respuesta HTML.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Herramienta, Contratista, Prestamo


# ==============================================================
# VISTA PÚBLICA — Página principal visible para todos
# ==============================================================

def inicio(request):
    """
    Vista pública: muestra solo los equipos disponibles para arriendo.
    No requiere login. Es la página de inicio del sitio.
    """
    herramientas = Herramienta.objects.filter(estado='disponible').order_by('nombre')
    return render(request, 'herramientas/index.html', {'herramientas': herramientas})


def equipos_publicos(request):
    """
    Vista pública de solo lectura: muestra la flota completa de equipos
    con sus estados visuales (badges), precios y especificaciones técnicas.
    No requiere login y está protegida contra modificaciones.
    """
    herramientas = Herramienta.objects.all().order_by('nombre')
    return render(request, 'herramientas/equipos_publicos.html', {'herramientas': herramientas})


# ==============================================================
# CATÁLOGO INTERNO — Solo para personal autenticado
# ==============================================================

@login_required
def catalogo(request):
    """
    Vista privada: muestra TODO el inventario con estados y acciones.
    Requiere login (redirige a /login/ si no está autenticado).
    """
    herramientas = Herramienta.objects.all().order_by('nombre')
    total = herramientas.count()
    disponibles = herramientas.filter(estado='disponible').count()
    en_uso = herramientas.filter(estado='en_uso').count()
    mantenimiento = herramientas.filter(estado='mantenimiento').count()
    return render(request, 'herramientas/catalogo.html', {
        'herramientas': herramientas,
        'total': total,
        'disponibles': disponibles,
        'en_uso': en_uso,
        'mantenimiento': mantenimiento,
    })


@login_required
def agregar_herramienta(request):
    """
    Vista privada: formulario para agregar un nuevo equipo al inventario.
    GET: muestra el formulario vacío.
    POST: guarda el nuevo equipo y redirige al catálogo.
    """
    if request.method == 'POST':
        # Extraer datos del formulario
        codigo_sku = request.POST.get('codigo_sku', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        marca = request.POST.get('marca', 'Genérica').strip()
        especificaciones = request.POST.get('especificaciones', '').strip()
        precio_diario = request.POST.get('precio_diario', 0)
        estado = request.POST.get('estado', 'disponible')
        fecha_mant = request.POST.get('fecha_proximo_mantenimiento') or None

        # Validación básica: SKU y nombre son obligatorios
        if not codigo_sku or not nombre:
            messages.error(request, 'El SKU y el nombre son obligatorios.')
            return render(request, 'herramientas/agregar.html')

        # Crear el registro en la base de datos
        Herramienta.objects.create(
            codigo_sku=codigo_sku,
            nombre=nombre,
            marca=marca,
            especificaciones=especificaciones,
            precio_diario=int(precio_diario) if precio_diario else 0,
            estado=estado,
            fecha_proximo_mantenimiento=fecha_mant,
        )
        messages.success(request, f'Equipo "{nombre}" agregado correctamente.')
        return redirect('catalogo')

    # GET: mostrar formulario vacío
    return render(request, 'herramientas/agregar.html')


@login_required
def editar_herramienta(request, id):
    """
    Vista privada: edita un equipo existente por su ID.
    get_object_or_404 retorna 404 si el ID no existe (evita errores).
    GET: muestra formulario con datos actuales.
    POST: actualiza y redirige al catálogo.
    """
    herramienta = get_object_or_404(Herramienta, id=id)

    if request.method == 'POST':
        herramienta.codigo_sku = request.POST.get('codigo_sku', herramienta.codigo_sku).strip()
        herramienta.nombre = request.POST.get('nombre', herramienta.nombre).strip()
        herramienta.marca = request.POST.get('marca', herramienta.marca).strip()
        herramienta.especificaciones = request.POST.get('especificaciones', '').strip()
        precio = request.POST.get('precio_diario', herramienta.precio_diario)
        herramienta.precio_diario = int(precio) if precio else 0
        herramienta.estado = request.POST.get('estado', herramienta.estado)
        fecha_mant = request.POST.get('fecha_proximo_mantenimiento') or None
        herramienta.fecha_proximo_mantenimiento = fecha_mant
        herramienta.save()
        messages.success(request, f'Equipo "{herramienta.nombre}" actualizado.')
        return redirect('catalogo')

    return render(request, 'herramientas/editar.html', {'herramienta': herramienta})


@login_required
def eliminar_herramienta(request, id):
    """
    Elimina un equipo del inventario.
    SOLO acepta POST para evitar eliminaciones accidentales por GET (error 405 intencional con GET).
    Si el equipo tiene préstamos activos, falla silenciosamente por la regla PROTECT.
    """
    if request.method == 'POST':
        herramienta = get_object_or_404(Herramienta, id=id)
        try:
            nombre = herramienta.nombre
            herramienta.delete()
            messages.success(request, f'Equipo "{nombre}" eliminado.')
        except Exception:
            # No se puede eliminar si tiene préstamos asociados (FK PROTECT)
            messages.error(request, 'No se puede eliminar: el equipo tiene préstamos asociados.')
    return redirect('catalogo')


# ==============================================================
# PRÉSTAMOS — Control de salida y entrada de equipos
# ==============================================================

@login_required
def prestamos(request):
    """
    Vista privada: gestiona préstamos de equipos a contratistas.
    GET: muestra formulario + historial de préstamos.
    POST: registra un nuevo préstamo y cambia el estado del equipo a 'en_uso'.
    """
    if request.method == 'POST':
        herramienta_id = request.POST.get('herramienta')
        contratista_id = request.POST.get('contratista')
        fecha_devolucion = request.POST.get('fecha_devolucion')
        firma = request.POST.get('firma_digital', '').strip()

        # Validación: todos los campos son obligatorios
        if not herramienta_id or not contratista_id or not fecha_devolucion:
            messages.error(request, 'Debes completar todos los campos del formulario.')
        else:
            try:
                herramienta = get_object_or_404(Herramienta, id=herramienta_id, estado='disponible')
                # Crear el registro de préstamo (DateField acepta string YYYY-MM-DD directamente)
                Prestamo.objects.create(
                    herramienta_id=herramienta_id,
                    contratista_id=contratista_id,
                    fecha_devolucion_esperada=fecha_devolucion,
                    firma_digital=firma,
                )
                # Cambiar el estado del equipo a "En Uso"
                herramienta.estado = 'en_uso'
                herramienta.save()
                messages.success(request, f'Préstamo de "{herramienta.nombre}" registrado.')
            except Exception as e:
                messages.error(request, f'Error al registrar el préstamo: {str(e)}')

        # Siempre redirigir después del POST (patrón PRG: Post/Redirect/Get)
        return redirect('prestamos')

    # GET: preparar datos para el formulario y el historial
    herramientas_disp = Herramienta.objects.filter(estado='disponible')
    # Solo contratistas no morosos pueden recibir equipos
    lista_contratistas = Contratista.objects.filter(moroso=False)
    lista_prestamos = Prestamo.objects.select_related('herramienta', 'contratista').order_by('-fecha_entrega')

    return render(request, 'herramientas/prestamos.html', {
        'herramientas': herramientas_disp,
        'contratistas': lista_contratistas,
        'prestamos': lista_prestamos,
    })


@login_required
def devolver_prestamo(request, id):
    """
    Registra la devolución de un equipo prestado.
    SOLO acepta POST (formulario pequeño en el template) para evitar error 405.
    Al devolver: marca el préstamo como devuelto y libera la herramienta.
    """
    if request.method == 'POST':
        prestamo = get_object_or_404(Prestamo, id=id)
        if not prestamo.devuelto:
            # Marcar el préstamo como finalizado
            prestamo.devuelto = True
            prestamo.save()
            # Liberar la herramienta (vuelve a 'disponible')
            prestamo.herramienta.estado = 'disponible'
            prestamo.herramienta.save()
            messages.success(request, f'"{prestamo.herramienta.nombre}" marcado como devuelto.')
        else:
            messages.warning(request, 'Este préstamo ya fue cerrado anteriormente.')
    return redirect('prestamos')


# ==============================================================
# CONTRATISTAS — Base de datos de personas habilitadas
# ==============================================================

@login_required
def contratistas(request):
    """
    Vista privada: lista y registra contratistas.
    GET: muestra la tabla con todos los contratistas.
    POST: crea un nuevo contratista.
    """
    if request.method == 'POST':
        rut = request.POST.get('rut', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        empresa = request.POST.get('empresa', '').strip()
        telefono = request.POST.get('telefono', '').strip()

        if not rut or not nombre:
            messages.error(request, 'El RUT y el nombre son obligatorios.')
        elif Contratista.objects.filter(rut=rut).exists():
            # Evitar duplicados por RUT
            messages.error(request, f'Ya existe un contratista con el RUT {rut}.')
        else:
            Contratista.objects.create(rut=rut, nombre=nombre, empresa=empresa, telefono=telefono)
            messages.success(request, f'Contratista "{nombre}" registrado correctamente.')
        return redirect('contratistas')

    lista_contratistas = Contratista.objects.all().order_by('nombre')
    return render(request, 'herramientas/contratistas.html', {'contratistas': lista_contratistas})


@login_required
def eliminar_contratista(request, id):
    """
    Elimina un contratista de la base de datos.
    SOLO acepta POST para evitar eliminaciones por GET (error 405 intencional).
    Si tiene préstamos, falla por la regla PROTECT de la FK.
    """
    if request.method == 'POST':
        contratista = get_object_or_404(Contratista, id=id)
        try:
            nombre = contratista.nombre
            contratista.delete()
            messages.success(request, f'Contratista "{nombre}" eliminado.')
        except Exception:
            # No se puede eliminar si tiene préstamos asociados (FK PROTECT)
            messages.error(request, 'No se puede eliminar: tiene préstamos registrados.')
    return redirect('contratistas')


@login_required
def toggle_moroso(request, id):
    """
    Alterna el estado moroso/habilitado de un contratista.
    SOLO acepta POST. Si está moroso lo habilita, si está habilitado lo bloquea.
    """
    if request.method == 'POST':
        contratista = get_object_or_404(Contratista, id=id)
        contratista.moroso = not contratista.moroso  # Invertir el estado actual
        contratista.save()
        estado = "bloqueado" if contratista.moroso else "habilitado"
        messages.success(request, f'Contratista "{contratista.nombre}" ahora está {estado}.')
    return redirect('contratistas')
