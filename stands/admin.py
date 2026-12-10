from django.contrib import admin, messages
from .models import Usuario, Stand, Reserva, Pago, TransferenciaBloqueados, Notificacion
from . import logica


@admin.register(Stand)
class StandAdmin(admin.ModelAdmin):
    list_display = ('numero', 'ancho', 'largo', 'precio', 'estado')
    list_filter = ('estado',)


@admin.register(TransferenciaBloqueados)
class TransferenciaAdmin(admin.ModelAdmin):
    list_display = ('codigo_acceso', 'stand', 'usuario', 'estado', 'fecha_acceso')
    list_filter = ('estado',)
    readonly_fields = ('codigo_acceso', 'estado', 'fecha_acceso', 'reserva')

    def save_model(self, request, obj, form, change):
        if change:
            super().save_model(request, obj, form, change)
            return
        try:
            logica.bloquear_stand_para(obj.usuario, obj.stand)
            messages.success(request, f'Stand {obj.stand.numero} bloqueado y token enviado 🔑')
        except ValueError as e:
            messages.error(request, str(e))


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'stand', 'estado', 'fecha_limite', 'monto_pagado')
    list_filter = ('estado',)


admin.site.register(Usuario)
admin.site.register(Pago)
admin.site.register(Notificacion)