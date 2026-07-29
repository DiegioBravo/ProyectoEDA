from django.shortcuts import render, get_object_or_404
from datasets.models import Dataset
from .utils.pandas_eda import reporte_completo as eda_pandas
from .utils.polars_eda import reporte_completo as eda_polars
from .utils.benchmark import benchmark_completo


def _df_to_template(df):
    if df is None or df.empty:
        return []
    return df.to_dict("records")


def _cat_to_template(categoricas):
    resultado = {}
    for col, tbl in categoricas.items():
        resultado[col] = _df_to_template(tbl) if hasattr(tbl, 'to_dict') else tbl
    return resultado


def eda_report(request, dataset_id):
    dataset = get_object_or_404(Dataset, pk=dataset_id)
    df = dataset.get_dataframe(engine="pandas")
    reporte = eda_pandas(df, nombre_dataset=dataset.nombre)

    context = {
        "dataset": dataset,
        "motor": "Pandas",
        "reporte": {
            "nombre": reporte["nombre"],
            "resumen": reporte["resumen"],
            "estadisticas": _df_to_template(reporte["estadisticas"]),
            "nulos": _df_to_template(reporte["nulos"]),
            "categoricas": _cat_to_template(reporte["categoricas"]),
            "correlacion": {
                "columnas": list(reporte["correlacion"].columns),
                "datos": _df_to_template(reporte["correlacion"].reset_index()),
            } if not reporte["correlacion"].empty else None,
            "outliers": _df_to_template(reporte["outliers"]),
            "num_numericas": reporte["num_numericas"],
            "num_categoricas": reporte["num_categoricas"],
            "graficos": reporte["graficos"],
        },
    }
    return render(request, "analysis/eda_report.html", context)


def eda_report_polars(request, dataset_id):
    dataset = get_object_or_404(Dataset, pk=dataset_id)
    df = dataset.get_dataframe(engine="polars")
    reporte = eda_polars(df, nombre_dataset=dataset.nombre)

    context = {
        "dataset": dataset,
        "motor": "Polars",
        "reporte": reporte,
    }
    return render(request, "analysis/eda_report.html", context)


def benchmark_view(request, dataset_id):
    dataset = get_object_or_404(Dataset, pk=dataset_id)
    resultados = benchmark_completo(dataset.archivo.path)

    context = {
        "dataset": dataset,
        "resultados": resultados,
    }
    return render(request, "analysis/benchmark.html", context)
