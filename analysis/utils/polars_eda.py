import io
import base64
import numpy as np
import polars as pl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["figure.dpi"] = 100
sns.set_style("whitegrid")


def clasificar_columnas(df):
    """Separa las columnas en numericas y categoricas (Polars)."""
    numericas = []
    categoricas = []
    for col in df.columns:
        dtype = df.schema[col]
        if dtype in [pl.Int32, pl.Int64, pl.Float32, pl.Float64]:
            numericas.append(col)
        else:
            categoricas.append(col)
    return numericas, categoricas


def resumen_general(df):
    """Devuelve shape, nombres, tipos de datos y memoria."""
    return {
        "filas": df.height,
        "columnas": df.width,
        "nombres": df.columns,
        "tipos": {col: str(df.schema[col]) for col in df.columns},
        "memoria_kb": round(df.estimated_size("kb"), 2),
    }


def estadisticas_descriptivas(df, numericas):
    """Media, mediana, std, min, max, cuartiles, skew, kurtosis (Polars)."""
    if not numericas:
        return []
    resultados = []
    for col in numericas:
        stats = df.select(
            [
                pl.col(col).count().alias("conteo"),
                pl.col(col).mean().alias("media"),
                pl.col(col).std().alias("desv_estandar"),
                pl.col(col).min().alias("minimo"),
                pl.col(col).quantile(0.25).alias("25%"),
                pl.col(col).median().alias("mediana"),
                pl.col(col).quantile(0.75).alias("75%"),
                pl.col(col).max().alias("maximo"),
                pl.col(col).skew().alias("sesgo"),
                pl.col(col).kurtosis().alias("curtosis"),
                pl.col(col).var().alias("varianza"),
            ]
        )
        row = {"variable": col}
        for k, v in stats.row(0, named=True).items():
            row[k] = round(v, 2) if isinstance(v, (int, float)) and k != "conteo" else v
        resultados.append(row)
    return resultados


def analisis_nulos(df):
    """Tabla de valores nulos (Polars)."""
    nulos = []
    for col in df.columns:
        n = df[col].null_count()
        if n > 0:
            nulos.append(
                {
                    "variable": col,
                    "nulos": n,
                    "porcentaje": round(n / df.height * 100, 2),
                }
            )
    if not nulos:
        return [{"mensaje": "No hay valores nulos en el dataset"}]
    return nulos


def analisis_categoricas(df, categoricas):
    """Para cada columna categorica: conteo y frecuencia (Polars)."""
    resultados = {}
    for col in categoricas:
        tabla = (
            df.group_by(col)
            .agg(pl.len().alias("conteo"))
            .with_columns(
                (pl.col("conteo") / df.height * 100).round(2).alias("porcentaje")
            )
            .sort("conteo", descending=True)
        )
        resultados[col] = [
            {"valor": row[col], "conteo": row["conteo"], "porcentaje": row["porcentaje"]}
            for row in tabla.iter_rows(named=True)
        ]
    return resultados


def matriz_correlacion(df, numericas):
    """Matriz de correlacion de Pearson (Polars)."""
    if len(numericas) < 2:
        return None
    corr = df.select(
        [pl.corr(pl.col(a), pl.col(b)).alias(f"{a}_vs_{b}")
         for i, a in enumerate(numericas)
         for j, b in enumerate(numericas)]
    )
    n = len(numericas)
    datos = []
    for i in range(n):
        row = {"index": numericas[i]}
        for j in range(n):
            if i <= j:
                idx = i * n + j
            else:
                idx = j * n + i
            val = corr.row(0)[idx]
            row[numericas[j]] = round(val, 3) if val is not None else 0.0
        datos.append(row)
    return {"columnas": numericas, "datos": datos}


def detectar_outliers(df, numericas):
    """Usa el metodo IQR para detectar outliers (Polars)."""
    resultados = []
    for col in numericas:
        q1 = df.select(pl.col(col).quantile(0.25)).row(0)[0]
        q3 = df.select(pl.col(col).quantile(0.75)).row(0)[0]
        iqr = q3 - q1
        inferior = q1 - 1.5 * iqr
        superior = q3 + 1.5 * iqr
        outliers_count = df.filter(
            (pl.col(col) < inferior) | (pl.col(col) > superior)
        ).height
        resultados.append(
            {
                "variable": col,
                "min": round(inferior, 2),
                "max": round(superior, 2),
                "outliers": outliers_count,
                "porcentaje": round(outliers_count / df.height * 100, 2),
            }
        )
    return resultados


def _fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    img = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return img


def generar_histogramas(df, numericas):
    """Genera histogramas para las primeras 9 columnas numericas."""
    cols = numericas[:9]
    if not cols:
        return None
    pdf = df.select(cols).to_pandas()
    n = len(cols)
    filas = (n + 2) // 3
    fig, axes = plt.subplots(filas, 3, figsize=(14, filas * 3.5))
    axes = axes.flatten()
    for i, col in enumerate(cols):
        pdf[col].hist(bins=30, ax=axes[i], color="steelblue", edgecolor="white")
        axes[i].set_title(col, fontsize=11)
    for j in range(i + 1, len(axes)):
        axes[j].axis("off")
    fig.tight_layout()
    return _fig_to_base64(fig)


def generar_boxplots(df, numericas):
    """Genera boxplots para las primeras 9 columnas numericas."""
    cols = numericas[:9]
    if not cols:
        return None
    pdf = df.select(cols).to_pandas()
    n = len(cols)
    filas = (n + 2) // 3
    fig, axes = plt.subplots(filas, 3, figsize=(14, filas * 3.5))
    axes = axes.flatten()
    for i, col in enumerate(cols):
        axes[i].boxplot(pdf[col].dropna(), vert=True, patch_artist=True)
        axes[i].set_title(col, fontsize=11)
    for j in range(i + 1, len(axes)):
        axes[j].axis("off")
    fig.tight_layout()
    return _fig_to_base64(fig)


def generar_correlacion_heatmap(df, numericas):
    """Heatmap de la matriz de correlacion."""
    if len(numericas) < 2:
        return None
    corr = df.select(numericas).to_pandas().corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap="RdBu_r", center=0, fmt=".2f", ax=ax)
    ax.set_title("Matriz de Correlacion (Polars)", fontsize=14)
    fig.tight_layout()
    return _fig_to_base64(fig)


def generar_pairplot(df, numericas):
    """Pairplot de las primeras 5 columnas numericas."""
    cols = numericas[:5]
    if len(cols) < 2:
        return None
    pdf = df.select(cols).to_pandas()
    fig = sns.pairplot(pdf, diag_kind="hist", corner=True)
    fig.fig.suptitle("Pairplot (Polars)", y=1.02, fontsize=14)
    return _fig_to_base64(fig.fig)


def reporte_completo(df, nombre_dataset=""):
    """Ejecuta todos los analisis con Polars y devuelve diccionario."""
    numericas, categoricas = clasificar_columnas(df)
    reporte = {
        "nombre": nombre_dataset,
        "resumen": resumen_general(df),
        "estadisticas": estadisticas_descriptivas(df, numericas),
        "nulos": analisis_nulos(df),
        "categoricas": analisis_categoricas(df, categoricas),
        "correlacion": matriz_correlacion(df, numericas),
        "outliers": detectar_outliers(df, numericas),
        "num_numericas": len(numericas),
        "num_categoricas": len(categoricas),
        "graficos": {
            "histogramas": generar_histogramas(df, numericas),
            "boxplots": generar_boxplots(df, numericas),
            "heatmap": generar_correlacion_heatmap(df, numericas),
            "pairplot": generar_pairplot(df, numericas),
        },
    }
    return reporte
