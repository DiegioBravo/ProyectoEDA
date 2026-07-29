import time
import numpy as np
import pandas as pd
import polars as pl


def _medir_tiempo(func, *args, **kwargs):
    """Ejecuta una funcion y devuelve (resultado, tiempo_segundos)."""
    inicio = time.perf_counter()
    resultado = func(*args, **kwargs)
    fin = time.perf_counter()
    return resultado, round(fin - inicio, 4)


def benchmark_completo(filepath):
    """
    Ejecuta las mismas operaciones en Pandas y Polars y compara tiempos.
    Devuelve un dict con los resultados de cada operacion.
    """
    resultados = []

    # --- CARGA DE ARCHIVO ---
    _, tiempo_pd = _medir_tiempo(pd.read_csv, filepath)
    _, tiempo_pl = _medir_tiempo(pl.read_csv, filepath)
    resultados.append(
        {
            "operacion": "Carga de CSV",
            "pandas_s": tiempo_pd,
            "polars_s": tiempo_pl,
            "diferencia": _diff(tiempo_pd, tiempo_pl),
        }
    )

    df_pd = pd.read_csv(filepath)
    df_pl = pl.read_csv(filepath)

    # --- DESCRIBE (estadisticas basicas) ---
    _, t_pd = _medir_tiempo(df_pd.describe)
    _, t_pl = _medir_tiempo(lambda: df_pl.describe())
    resultados.append(_registro("Estadisticas descriptivas", t_pd, t_pl))

    # --- CONTAR NULOS ---
    _, t_pd = _medir_tiempo(lambda: df_pd.isnull().sum())
    _, t_pl = _medir_tiempo(lambda: df_pl.null_count())
    resultados.append(_registro("Conteo de valores nulos", t_pd, t_pl))

    # --- MEDIA POR COLUMNA ---
    cols_num_pd = df_pd.select_dtypes(include=[np.number]).columns.tolist()
    numericas_pl = [
        col for col, dtype in df_pl.schema.items()
        if dtype in [pl.Int32, pl.Int64, pl.Float32, pl.Float64]
    ]

    # --- MEDIA POR COLUMNA ---
    _, t_pd = _medir_tiempo(lambda: df_pd.mean(numeric_only=True))
    _, t_pl = _medir_tiempo(lambda: df_pl.select([pl.col(c).mean() for c in numericas_pl]))
    resultados.append(_registro("Media por columna", t_pd, t_pl))

    # --- MEDIANA POR COLUMNA ---
    _, t_pd = _medir_tiempo(lambda: df_pd.median(numeric_only=True))
    _, t_pl = _medir_tiempo(lambda: df_pl.select([pl.col(c).median() for c in numericas_pl]))
    resultados.append(_registro("Mediana por columna", t_pd, t_pl))
    _, t_pd = _medir_tiempo(lambda: df_pd[cols_num_pd].corr())
    _, t_pl = _medir_tiempo(
        lambda: df_pl.select(numericas_pl).to_pandas().corr()
    )
    resultados.append(_registro("Matriz de correlacion", t_pd, t_pl))

    # --- AGRUPACION (group_by) ---
    categoricas_pd = df_pd.select_dtypes(exclude=[np.number]).columns.tolist()
    categoricas_pl = [
        col for col, dtype in df_pl.schema.items()
        if dtype not in [pl.Int32, pl.Int64, pl.Float32, pl.Float64]
    ]
    if categoricas_pd:
        cat = categoricas_pd[0]
        _, t_pd = _medir_tiempo(
            lambda: df_pd.groupby(cat).size()
        )
        if categoricas_pl:
            cat_pl = categoricas_pl[0]
            _, t_pl = _medir_tiempo(
                lambda: df_pl.group_by(cat_pl).agg(pl.len())
            )
            resultados.append(_registro(f"Group by ({cat})", t_pd, t_pl))

    # --- FILTRADO ---
    if cols_num_pd:
        col = cols_num_pd[0]
        med = df_pd[col].median()
        _, t_pd = _medir_tiempo(lambda: df_pd[df_pd[col] > med])
        _, t_pl = _medir_tiempo(lambda: df_pl.filter(pl.col(col) > med))
        resultados.append(_registro(f"Filtrado (> mediana de {col})", t_pd, t_pl))

    # --- ORDENAMIENTO ---
    if cols_num_pd:
        col = cols_num_pd[0]
        _, t_pd = _medir_tiempo(lambda: df_pd.sort_values(col))
        _, t_pl = _medir_tiempo(lambda: df_pl.sort(col))
        resultados.append(_registro(f"Ordenamiento por {col}", t_pd, t_pl))

    total_pd = sum(r["pandas_s"] for r in resultados)
    total_pl = sum(r["polars_s"] for r in resultados)

    return {
        "operaciones": resultados,
        "total_pandas": round(total_pd, 4),
        "total_polars": round(total_pl, 4),
        "diferencia_total": _diff(total_pd, total_pl),
        "ganador": "Polars" if total_pl < total_pd else "Pandas",
    }


def _registro(operacion, t_pd, t_pl):
    return {
        "operacion": operacion,
        "pandas_s": t_pd,
        "polars_s": t_pl,
        "diferencia": _diff(t_pd, t_pl),
    }


def _diff(t_pd, t_pl):
    """Devuelve { 'veces': float, 'mas_rapido': 'Pandas'|'Polars'|'Empate' }."""
    if t_pl == 0 and t_pd == 0:
        return {"veces": 1.0, "mas_rapido": "Empate"}
    if t_pl == 0:
        return {"veces": round(t_pd / 0.0001, 2), "mas_rapido": "Polars"}
    if t_pd == 0:
        return {"veces": round(t_pl / 0.0001, 2), "mas_rapido": "Pandas"}
    if t_pd < t_pl:
        return {"veces": round(t_pl / t_pd, 2), "mas_rapido": "Pandas"}
    return {"veces": round(t_pd / t_pl, 2), "mas_rapido": "Polars"}
