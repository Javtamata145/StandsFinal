from django.db import models
# Create your models here.

# ========== ENUMS (las opciones fijas) ==========

class EstadoStand(models.TextChoices):
    DISPONIBLE = 'DISPONIBLE', 'Disponible'
    RESERVADO = 'RESERVADO', 'Reservado'
    OCUPADO = 'OCUPADO', 'Ocupado'
    BLOQUEADO = 'BLOQUEADO', 'Bloqueado'


class EstadoReserva(models.TextChoices):
    PENDIENTE = 'PENDIENTE', 'Pendiente'
    CONFIRMADA = 'CONFIRMADA', 'Confirmada'
    CANCELADA = 'CANCELADA', 'Cancelada'
    VENCIDA = 'VENCIDA', 'Vencida'


# ========== TABLAS ==========

class Usuario(models.Model):
    nombre_usuario_editorial = models.CharField(max_length=150)
    correo = models.EmailField(unique=True)
    contrasena_hash = models.CharField(max_length=255)
    telefono = models.CharField(max_length=20)

    def __str__(self):
        return self.nombre_usuario_editorial #metodo para pasar las cosas a string osea como tostring()

#self es como el this de java, en python tienes que ponerlo en cada metodo que hagas


class Stand(models.Model):
    numero = models.IntegerField(unique=True)
    ancho = models.FloatField()
    largo = models.FloatField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(
        max_length=20,
        choices=EstadoStand.choices,
        default=EstadoStand.DISPONIBLE,
    )

    def __str__(self):
        return f"Stand {self.numero}"


class Reserva(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT)
    stand = models.ForeignKey(Stand, on_delete=models.PROTECT)
    fecha_reserva = models.DateField(auto_now_add=True)
    fecha_limite = models.DateField()
    monto_pagado = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estado = models.CharField(
        max_length=20,
        choices=EstadoReserva.choices,
        default=EstadoReserva.PENDIENTE,
    )

    def __str__(self):
        return f"Reserva {self.id} - {self.usuario} - {self.stand}"

    def saldo_pendiente(self):
        return self.stand.precio - self.monto_pagado


class Pago(models.Model):
    reserva = models.ForeignKey(Reserva, on_delete=models.PROTECT)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateTimeField(auto_now_add=True)
    tipo = models.CharField(max_length=30)
    confirmado = models.BooleanField(default=False)

    def __str__(self):
        return f"Pago {self.id} - ${self.monto}"


class TransferenciaBloqueados(models.Model):
    stand = models.ForeignKey(Stand, on_delete=models.CASCADE)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    reserva = models.ForeignKey(Reserva, on_delete=models.CASCADE, null=True, blank=True)
    codigo_acceso = models.CharField(max_length=50)
    estado = models.CharField(max_length=30)
    fecha_acceso = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Transferencia {self.codigo_acceso}"


class Notificacion(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=30)
    asunto = models.CharField(max_length=200)
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    leida = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.asunto} -> {self.usuario}"