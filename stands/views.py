from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Usuario, Stand, Reserva, Notificacion
from . import logica
# Create your views here.

def lista_stands(request): #aquí le llega la solicitud de la web
    stands = logica.stands_disponibles() #aquí está llamando a la logica de mi programa, el archivo para conectarlo
    return render(request, 'stands/lista_stands.html', {'stands': stands}) #aquí arama la página, toma el html y le mete los datos

def usuario_actual(request):
    uid = request.session.get('usuario_id')
    if uid is None:
        return None
    return Usuario.objects.filter(id=uid).first()


# ---------- páginas públicas ----------
def lista_stands(request):
    logica.marcar_reservas_vencidas()
    stands = logica.stands_disponibles()
    return render(request, 'stands/lista_stands.html', {'stands': stands})


def registro(request):
    if request.method == 'POST':
        try:
            usuario = logica.registrar_usuario(
                request.POST['nombre'],
                request.POST['correo'],
                request.POST['contrasena'],
                request.POST['telefono'],
            )
            guardar_sesion(request, usuario)
            messages.success(request, f'¡Bienvenido, {usuario.nombre_usuario_editorial}!')
            return redirect('lista_stands')
        except ValueError as e:
            messages.error(request, str(e))
    return render(request, 'stands/registro.html')


def login(request):
    if request.method == 'POST':
        try:
            usuario = logica.iniciar_sesion(request.POST['correo'], request.POST['contrasena'])
            guardar_sesion(request, usuario)
            messages.success(request, f'Hola de nuevo, {usuario.nombre_usuario_editorial} 👋')
            return redirect('lista_stands')
        except ValueError as e:
            messages.error(request, str(e))
    return render(request, 'stands/login.html')


def logout(request):
    request.session.flush()
    messages.info(request, 'Cerraste sesión')
    return redirect('lista_stands')


# ---------- páginas que piden sesión ----------
def reservar(request, stand_id):
    usuario = usuario_actual(request)
    if usuario is None:
        messages.error(request, 'Inicia sesión para reservar')
        return redirect('login')

    if request.method == 'POST':
        stand = get_object_or_404(Stand, id=stand_id)
        try:
            logica.reservar_stand(usuario, stand)
            messages.success(request, f'¡Reservaste el stand {stand.numero}! Tienes 7 días para pagar.')
        except ValueError as e:
            messages.error(request, str(e))
    return redirect('mis_reservas')


def mis_reservas(request):
    usuario = usuario_actual(request)
    if usuario is None:
        return redirect('login')
    reservas = logica.reservas_de(usuario)
    return render(request, 'stands/mis_reservas.html', {'reservas': reservas})


def pagar(request, reserva_id):
    usuario = usuario_actual(request)
    if usuario is None:
        return redirect('login')

    reserva = get_object_or_404(Reserva, id=reserva_id, usuario=usuario)

    if request.method == 'POST':
        try:
            pago = logica.registrar_pago(reserva, request.POST['monto'], request.POST['tipo'])
            logica.confirmar_pago(pago)
            messages.success(request, f'Pago de ${pago.monto} registrado 💸')
            return redirect('mis_reservas')
        except ValueError as e:
            messages.error(request, str(e))

    return render(request, 'stands/pagar.html', {'reserva': reserva})


def cancelar(request, reserva_id):
    usuario = usuario_actual(request)
    if usuario is None:
        return redirect('login')

    if request.method == 'POST':
        reserva = get_object_or_404(Reserva, id=reserva_id, usuario=usuario)
        try:
            logica.cancelar_reserva(reserva)
            messages.info(request, 'Reserva cancelada')
        except ValueError as e:
            messages.error(request, str(e))
    return redirect('mis_reservas')


def usar_token(request):
    usuario = usuario_actual(request)
    if usuario is None:
        return redirect('login')

    if request.method == 'POST':
        try:
            reserva = logica.usar_token(usuario, request.POST['token'])
            messages.success(request, f'🔑 Token válido. Reservaste el stand {reserva.stand.numero}.')
            return redirect('mis_reservas')
        except ValueError as e:
            messages.error(request, str(e))

    return render(request, 'stands/usar_token.html')


def notificaciones(request):
    usuario = usuario_actual(request)
    if usuario is None:
        return redirect('login')

    lista = list(logica.notificaciones_de(usuario))
    Notificacion.objects.filter(usuario=usuario, leida=False).update(leida=True)
    return render(request, 'stands/notificaciones.html', {'notificaciones': lista})