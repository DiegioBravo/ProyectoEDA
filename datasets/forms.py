from django import forms
from .models import Dataset

class DatasetUploadForm(forms.ModelForm):
    """
    Formulario para subir un nuevo dataset CSV.
    Valida que el archivo sea un CSV antes de guardarlo.
    """
    class Meta:
        model = Dataset
        fields = ["nombre", "descripcion", "archivo"]
        labels = {
            "nombre": "Nombre del dataset",
            "descripcion": "Descripcion (opcional)",
            "archivo": "Archivo CSV o Excel",
        }
        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: Datos de pacientes"
            }),
            "descripcion": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Describe brevemente el contenido..."
            }),
            "archivo": forms.FileInput(attrs={
                "class": "form-control"
            }),
        }

    def clean_archivo(self):
        archivo = self.cleaned_data.get("archivo")
        if archivo:
            if not (archivo.name.endswith(".csv") or archivo.name.endswith(".xlsx")):
                raise forms.ValidationError("Solo se permiten archivos CSV (.csv) o Excel (.xlsx)")
            if archivo.size > 50 * 1024 * 1024:
                raise forms.ValidationError("El archivo no puede superar los 50 MB")
        return archivo
