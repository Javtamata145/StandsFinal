from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_stands, name='lista_stands'),
]

"""
urlpatterns -> la lista de direcciones de tu app.
path('', views.lista_stands, ...) -> "cuando entren a la dirección vacía (la página principal), ejecuta la vista lista_stands".
name='lista_stands' -> un apodo para esa URL. Sirve para hacer links en el HTML sin escribir la dirección a mano.
"""

#ahora queda configurarlo con el de config 