from datetime import date, timedelta
from decimal import Decimal
import secrets

from django.contrib.auth.hashers import make_password
from django.utils import timezone
from django.contrib.auth.hashers import check_password

from .models import (
    Usuario, Stand, Reserva, Pago, TransferenciaBloqueados, Notificacion,
    EstadoStand, EstadoReserva,
)


# ==================== NOTIFICACIONES ====================

def crear_notificacion(usuario, tipo, asunto, mensaje):
    return Notificacion.objects.create(
        usuario=usuario,
        tipo=tipo,
        asunto=asunto,
        mensaje=mensaje,
    )


def notificaciones_de(usuario):
    # Las del usuario, las más nuevas primero
    return Notificacion.objects.filter(usuario=usuario).order_by('-fecha')


def marcar_leida(notificacion):
    notificacion.leida = True
    notificacion.save()
    return notificacion


# ==================== USUARIOS ====================

def registrar_usuario(nombre, correo, contrasena, telefono):
    if Usuario.objects.filter(correo=correo).exists():
        raise ValueError("Ya existe un usuario con ese correo")

    return Usuario.objects.create(
        nombre_usuario_editorial=nombre,
        correo=correo,
        contrasena_hash=make_password(contrasena),
        telefono=telefono,
    )


# ==================== STANDS ====================

def stands_disponibles():
    return Stand.objects.filter(estado=EstadoStand.DISPONIBLE).order_by('numero')


# ==================== RESERVAS ====================

def reservar_stand(usuario, stand, dias_para_pagar=7):
    if stand.estado != EstadoStand.DISPONIBLE:
        raise ValueError(f"El stand {stand.numero} no está disponible")

    reserva = Reserva.objects.create(
        usuario=usuario,
        stand=stand,
        fecha_limite=date.today() + timedelta(days=dias_para_pagar),
    )

    stand.estado = EstadoStand.RESERVADO
    stand.save()

    crear_notificacion(
        usuario,
        tipo='RESERVA',
        asunto=f'Reservaste el stand {stand.numero}',
        mensaje=f'Tienes hasta el {reserva.fecha_limite} para pagar ${stand.precio}.',
    )
    return reserva


def reservas_de(usuario):
    # Extra: "Mis reservas" de cada usuario
    return Reserva.objects.filter(usuario=usuario).order_by('-fecha_reserva')


def cancelar_reserva(reserva):
    if reserva.estado == EstadoReserva.CANCELADA:
        raise ValueError("Esta reserva ya estaba cancelada")
    if reserva.estado == EstadoReserva.CONFIRMADA:
        raise ValueError("No se puede cancelar una reserva ya pagada")

    reserva.estado = EstadoReserva.CANCELADA
    reserva.save()

    # El stand vuelve a estar libre
    stand = reserva.stand
    stand.estado = EstadoStand.DISPONIBLE
    stand.save()

    crear_notificacion(
        reserva.usuario,
        tipo='CANCELACION',
        asunto=f'Reserva del stand {stand.numero} cancelada',
        mensaje='Tu reserva fue cancelada y el stand quedó libre.',
    )
    return reserva


def marcar_reservas_vencidas():
    #la funcion no solo pone todas las reservas vencidas comot al si no que tambien devuelve cuantas vencidas fueron
    vencidas = Reserva.objects.filter(
        estado=EstadoReserva.PENDIENTE,
        fecha_limite__lt=date.today(),   # fecha límite ya pasó -- mayor que
    )

    contador = 0
    for reserva in vencidas: #agarrando del arreglo que se creo arriba
        reserva.estado = EstadoReserva.VENCIDA
        reserva.save()

        stand = reserva.stand
        stand.estado = EstadoStand.DISPONIBLE
        stand.save()

        crear_notificacion(
            reserva.usuario,
            tipo='VENCIMIENTO',
            asunto=f'Tu reserva del stand {stand.numero} venció',
            mensaje='No se completó el pago antes de la fecha límite.',
        )
        contador += 1

    return contador


# ==================== PAGOS ====================

def registrar_pago(reserva, monto, tipo):
    if reserva.estado != EstadoReserva.PENDIENTE:
        raise ValueError("Solo se puede pagar una reserva pendiente")

    monto = Decimal(str(monto))   # convierte lo que llegue (texto o número) a Decimal
    if monto <= 0:
        raise ValueError("El monto debe ser mayor a 0")

    return Pago.objects.create(
        reserva=reserva,
        monto=monto,
        tipo=tipo,
    )


def confirmar_pago(pago):
    # En esta funcion se genera un pago, además de agregarlo se actualiza el estado del stand de disponibilidad
    if pago.confirmado:
        raise ValueError("Este pago ya estaba confirmado")

    pago.confirmado = True
    pago.save()

    reserva = pago.reserva
    reserva.monto_pagado += pago.monto
    reserva.save()

    stand = reserva.stand

    if reserva.monto_pagado >= stand.precio:
        # Ya pagó completo
        reserva.estado = EstadoReserva.CONFIRMADA
        reserva.save()

        stand.estado = EstadoStand.OCUPADO
        stand.save()

        crear_notificacion(
            reserva.usuario,
            tipo='PAGO',
            asunto='Pago completo ✅',
            mensaje=f'Tu stand {stand.numero} quedó confirmado.',
        )
    else:
        # Pago parcial
        falta = stand.precio - reserva.monto_pagado
        crear_notificacion(
            reserva.usuario,
            tipo='PAGO',
            asunto='Pago recibido',
            mensaje=f'Recibimos ${pago.monto}. Te faltan ${falta}.',
        )

    return pago


# ==================== PREVENTA (TransferenciaBloqueados) ====================

def bloquear_stand_para(usuario, stand):
    """El admin aparta un stand para un usuario y le manda su token."""
    if stand.estado != EstadoStand.DISPONIBLE:
        raise ValueError(f"El stand {stand.numero} no está disponible para bloquear")

    stand.estado = EstadoStand.BLOQUEADO
    stand.save()

    token = secrets.token_hex(4).upper()   # ej. "A3F09B12"

    bloqueo = TransferenciaBloqueados.objects.create(
        stand=stand,
        usuario=usuario,
        codigo_acceso=token,
        estado='ACTIVO',
    )
    crear_notificacion(
        usuario,
        tipo='TOKEN',
        asunto=f'Tienes el stand {stand.numero} apartado 🔑',
        mensaje=f'Usa este token para comprarlo: {token}',
    )
    return bloqueo


def usar_token(usuario, token, dias_para_pagar=7):
    """El usuario mete su token y se le crea la reserva del stand bloqueado."""
    bloqueo = TransferenciaBloqueados.objects.filter(
        codigo_acceso=token.strip().upper(),
        usuario=usuario,          # el token tiene que ser SUYO
        estado='ACTIVO',
    ).first()

    if bloqueo is None:
        raise ValueError("Token inválido, ya usado o no es tuyo")

    stand = bloqueo.stand

    # Se libera solo un instante para que reservar_stand lo acepte
    stand.estado = EstadoStand.DISPONIBLE
    stand.save()
    reserva = reservar_stand(usuario, stand, dias_para_pagar)

    bloqueo.estado = 'USADO'
    bloqueo.fecha_acceso = timezone.now()
    bloqueo.reserva = reserva
    bloqueo.save()

    return reserva


def cancelar_bloqueo(bloqueo):
    """Por si el admin quiere quitar la preventa."""
    if bloqueo.estado != 'ACTIVO':
        raise ValueError("Este bloqueo ya no está activo")

    bloqueo.estado = 'CANCELADO'
    bloqueo.save()

    stand = bloqueo.stand
    stand.estado = EstadoStand.DISPONIBLE
    stand.save()
    return bloqueo

###################LOGIN#########################

def iniciar_sesion(correo, contrasena):
    usuario = Usuario.objects.filter(correo=correo).first()
    if usuario is None or not check_password(contrasena, usuario.contrasena_hash):
        raise ValueError("Correo o contraseña incorrectos")
    return usuario