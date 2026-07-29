from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Dataset
from .forms import DatasetUploadForm

def dataset_list(request):
    """
    Muestra todos los datasets subidos.
    Cada dataset se muestra con su nombre, filas, columnas y fecha.
    """
    datasets = Dataset.objects.all()
    return render(request, "datasets/dataset_list.html", {"datasets": datasets})

def dataset_upload(request):
    """
    Permite subir un nuevo archivo CSV.
    - Si es GET: muestra el formulario vacio
    - Si es POST: valida, guarda y calcula estadisticas basicas
    """
    if request.method == "POST":
        form = DatasetUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save()
            # Calcula automaticamente filas, columnas y tamano
            dataset.calcular_estadisticas()
            messages.success(request, f"Dataset '{dataset.nombre}' subido exitosamente")
            return redirect("datasets:lista")
    else:
        form = DatasetUploadForm()

    return render(request, "datasets/dataset_upload.html", {"form": form})
