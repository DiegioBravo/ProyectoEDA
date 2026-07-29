from django.urls import path
from . import views

app_name = "datasets"

urlpatterns = [
    path("", views.dataset_list, name="lista"),
    path("subir/", views.dataset_upload, name="subir"),
]
