import io
import base64
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["figure.dpi"] = 100
sns.set_style("whitegrid")


def clasificar_columnas(df):
    """Separa las columnas en numericas y categoricas."""
    numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    categoricas = df.select_dtypes(exclude=[np.number]).columns.tolist()
    return numericas, categoricas


def resumen_general(df):
    """Devuelve shape, nombres, tipos de datos y memoria."""
    info = io.StringIO()
    df.info(buf=info)
    return {
        "filas": len(df),
        "columnas": len(df.columns),
        "nombres": list(df.columns),
        "tipos": {col: str(df[col].dtype) for col in df.columns},
        "memoria_kb": round(df.memory_usage(deep=True).sum() / 1024, 2),
        "info_str": info.getvalue(),
    }


def estadisticas_descriptivas(df, numericas):
    """Media, mediana, std, min, max, cuartiles, skew, kurtosis."""
    if not numericas:
        return pd.DataFrame()
    stats = df[numericas].describe(percentiles=[0.25, 0.5, 0.75]).T
    stats["mediana"] = df[numericas].median()
    stats["sesgo"] = df[numericas].skew()
    stats["curtosis"] = df[numericas].kurtosis()
    stats["varianza"] = df[numericas].var()
    stats = stats.rename(
        columns={
            "count": "conteo",
            "mean": "media",
            "std": "desv_estandar",
            "min": "minimo",
            "max": "maximo",
        }
    )
    stats = stats.round(2)
    return stats.reset_index().rename(columns={"index": "variable"})


def analisis_nulos(df):
    """Tabla de valores nulos: cantidad y porcentaje."""
    nulos = df.isnull().sum()
    nulos = nulos[nulos > 0]
    if len(nulos) == 0:
        return pd.DataFrame({"mensaje": ["No hay valores nulos en el dataset"]})
    resultado = pd.DataFrame({"nulos": nulos, "porcentaje": round(nulos / len(df) * 100, 2)})
    return resultado.reset_index().rename(columns={"index": "variable"})


def analisis_categoricas(df, categoricas):
    """Para cada columna categorica: conteo y frecuencia."""
    resultados = {}
    for col in categoricas:
        conteo = df[col].value_counts(dropna=False).reset_index()
        conteo.columns = ["valor", "conteo"]
        conteo["porcentaje"] = round(conteo["conteo"] / len(df) * 100, 2)
        resultados[col] = conteo
    return resultados


def matriz_correlacion(df, numericas):
    """Matriz de correlacion de Pearson."""
    if len(numericas) < 2:
        return pd.DataFrame()
    return df[numericas].corr(numeric_only=True).round(3)


def detectar_outliers(df, numericas):
    """Usa el metodo IQR para detectar outliers en cada columna numerica."""
    resultados = []
    for col in numericas:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        inferior = q1 - 1.5 * iqr
        superior = q3 + 1.5 * iqr
        outliers = df[(df[col] < inferior) | (df[col] > superior)][col]
        resultados.append(
            {
                "variable": col,
                "min": round(inferior, 2),
                "max": round(superior, 2),
                "outliers": len(outliers),
                "porcentaje": round(len(outliers) / len(df) * 100, 2),
            }
        )
    return pd.DataFrame(resultados)


def _fig_to_base64(fig):
    """Convierte una figura de matplotlib a base64 para incrustar en HTML."""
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
        return []
    n = len(cols)
    filas = (n + 2) // 3
    fig, axes = plt.subplots(filas, 3, figsize=(14, filas * 3.5))
    axes = axes.flatten()
    for i, col in enumerate(cols):
        df[col].hist(bins=30, ax=axes[i], color="steelblue", edgecolor="white")
        axes[i].set_title(col, fontsize=11)
        axes[i].set_xlabel("")
    for j in range(i + 1, len(axes)):
        axes[j].axis("off")
    fig.tight_layout()
    return _fig_to_base64(fig)


def generar_boxplots(df, numericas):
    """Genera boxplots para las primeras 9 columnas numericas."""
    cols = numericas[:9]
    if not cols:
        return []
    n = len(cols)
    filas = (n + 2) // 3
    fig, axes = plt.subplots(filas, 3, figsize=(14, filas * 3.5))
    axes = axes.flatten()
    for i, col in enumerate(cols):
        axes[i].boxplot(df[col].dropna(), vert=True, patch_artist=True)
        axes[i].set_title(col, fontsize=11)
    for j in range(i + 1, len(axes)):
        axes[j].axis("off")
    fig.tight_layout()
    return _fig_to_base64(fig)


def generar_correlacion_heatmap(df, numericas):
    """Heatmap de la matriz de correlacion."""
    if len(numericas) < 2:
        return None
    corr = df[numericas].corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap="RdBu_r", center=0, fmt=".2f", ax=ax)
    ax.set_title("Matriz de Correlacion", fontsize=14)
    fig.tight_layout()
    return _fig_to_base64(fig)


def generar_pairplot(df, numericas):
    """Pairplot de las primeras 5 columnas numericas."""
    cols = numericas[:5]
    if len(cols) < 2:
        return None
    fig = sns.pairplot(df[cols], diag_kind="hist", corner=True)
    fig.fig.suptitle("Pairplot", y=1.02, fontsize=14)
    return _fig_to_base64(fig.fig)


def reporte_completo(df, nombre_dataset=""):
    """Ejecuta todos los analisis y devuelve un diccionario con resultados."""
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
