from django.shortcuts import render

def home(request):
    # Pagina principal del proyecto
    return render(request, "core/home.html")
