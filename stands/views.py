from django.shortcuts import render
from . import logica
# Create your views here.

def lista_stands(request): #aquí le llega la solicitud de la web
    stands = logica.stands_disponibles() #aquí está llamando a la logica de mi programa, el archivo para conectarlo
    return render(request, 'stands/lista_stands.html', {'stands': stands}) #aquí arama la página, toma el html y le mete los datos