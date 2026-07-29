from django.urls import path
from . import views

app_name = "analysis"

urlpatterns = [
    path("<int:dataset_id>/", views.eda_report, name="reporte"),
    path("<int:dataset_id>/polars/", views.eda_report_polars, name="reporte_polars"),
    path("<int:dataset_id>/benchmark/", views.benchmark_view, name="benchmark"),
]
