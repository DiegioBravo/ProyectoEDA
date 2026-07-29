import os
import pandas as pd
from django.db import models
from django.urls import reverse

class Dataset(models.Model):
    """
    Representa un archivo CSV subido por el usuario.
    Cada dataset guarda el archivo, estadisticas basicas y metadatos.
    """
    nombre = models.CharField(
        max_length=255,
        verbose_name="Nombre del dataset",
        help_text="Un nombre descriptivo para identificar este dataset"
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripcion",
        help_text="Describe de que se trata este conjunto de datos"
    )
    archivo = models.FileField(
        upload_to="datasets/",
        verbose_name="Archivo CSV o Excel",
        help_text="Selecciona el archivo CSV (.csv) o Excel (.xlsx) con tus datos"
    )
    filas = models.IntegerField(
        default=0,
        verbose_name="Numero de filas",
        help_text="Se calcula automaticamente al subir el archivo"
    )
    columnas = models.IntegerField(
        default=0,
        verbose_name="Numero de columnas",
        help_text="Se calcula automaticamente al subir el archivo"
    )
    tamano_mb = models.FloatField(
        default=0.0,
        verbose_name="Tamano (MB)",
        help_text="Tamano del archivo en megabytes"
    )
    creado = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de subida"
    )
    actualizado = models.DateTimeField(
        auto_now=True,
        verbose_name="Ultima actualizacion"
    )

    class Meta:
        verbose_name = "Dataset"
        verbose_name_plural = "Datasets"
        ordering = ["-creado"]

    def __str__(self):
        return self.nombre

    def get_absolute_url(self):
        return reverse("datasets:detalle", kwargs={"pk": self.pk})

    def get_dataframe(self, engine="pandas"):
        """
        Carga el archivo (CSV o Excel) como DataFrame.
        - engine='pandas': devuelve pd.DataFrame
        - engine='polars': devuelve pl.DataFrame
        """
        filepath = self.archivo.path
        ext = os.path.splitext(filepath)[1].lower()
        if ext in (".xlsx", ".xls"):
            if engine == "polars":
                import polars as pl
                return pl.read_excel(filepath)
            return pd.read_excel(filepath)
        if engine == "polars":
            import polars as pl
            return pl.read_csv(filepath)
        return pd.read_csv(filepath)

    def calcular_estadisticas(self):
        """
        Lee el archivo y actualiza las columnas y filas del modelo.
        Se llama automaticamente cuando se sube un archivo.
        """
        try:
            ext = os.path.splitext(self.archivo.path)[1].lower()
            if ext in (".xlsx", ".xls"):
                df = pd.read_excel(self.archivo.path)
            else:
                df = pd.read_csv(self.archivo.path)
            self.filas = len(df)
            self.columnas = len(df.columns)
            if self.archivo.size:
                self.tamano_mb = round(self.archivo.size / (1024 * 1024), 2)
            self.save()
        except Exception as e:
            print(f"Error al leer el archivo: {e}")
