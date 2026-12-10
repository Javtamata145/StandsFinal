
from django.contrib import admin
from .models import Usuario, Stand, Reserva, Pago, TransferenciaBloqueados, Notificacion
# Register your models here.

admin.site.register(Usuario)
admin.site.register(Stand)
admin.site.register(Reserva)
admin.site.register(Pago)
admin.site.register(TransferenciaBloqueados)
admin.site.register(Notificacion)