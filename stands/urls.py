from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_stands, name='lista_stands'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('reservar/<int:stand_id>/', views.reservar, name='reservar'),
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
    path('pagar/<int:reserva_id>/', views.pagar, name='pagar'),
    path('cancelar/<int:reserva_id>/', views.cancelar, name='cancelar'),
    path('token/', views.usar_token, name='usar_token'),
    path('notificaciones/', views.notificaciones, name='notificaciones'),
]

"""
urlpatterns -> la lista de direcciones de tu app.
path('', views.lista_stands, ...) -> "cuando entren a la dirección vacía (la página principal), ejecuta la vista lista_stands".
name='lista_stands' -> un apodo para esa URL. Sirve para hacer links en el HTML sin escribir la dirección a mano.
"""

#ahora queda configurarlo con el de config 

#y se agregan los nuevos ppaths de vista que se agregaron