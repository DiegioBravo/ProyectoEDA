import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from datasets.models import Dataset
from .utils.charts import dashboard_completo, scatter_2d


def dashboard_view(request, dataset_id):
    """Vista principal del dashboard interactivo."""
    dataset = get_object_or_404(Dataset, pk=dataset_id)
    df = dataset.get_dataframe(engine="pandas")
    graficos = dashboard_completo(df, nombre_dataset=dataset.nombre)

    context = {
        "dataset": dataset,
        "graficos": graficos,
    }
    return render(request, "dashboards/dashboard.html", context)


def scatter_api(request, dataset_id):
    """Endpoint JSON para actualizar el scatter 2D interactivamente."""
    dataset = get_object_or_404(Dataset, pk=dataset_id)
    df = dataset.get_dataframe(engine="pandas")
    x = request.GET.get("x")
    y = request.GET.get("y")
    if not x or not y or x not in df.columns or y not in df.columns:
        return JsonResponse({"error": "Invalid columns"}, status=400)
    # Validar que ambas sean numericas
    import numpy as np
    numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    if x not in numericas or y not in numericas:
        return JsonResponse({"error": "Both columns must be numeric"}, status=400)
    try:
        fig_json = scatter_2d(df, x, y)
        import json
        return JsonResponse(json.loads(fig_json))
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
