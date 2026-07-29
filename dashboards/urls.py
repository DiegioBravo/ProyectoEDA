from django.urls import path
from . import views

app_name = "dashboards"

urlpatterns = [
    path("<int:dataset_id>/", views.dashboard_view, name="dashboard"),
    path("scatter/<int:dataset_id>/", views.scatter_api, name="scatter_api"),
]
