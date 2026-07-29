import json
import numpy as np
import pandas as pd
import plotly
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def _fig_to_json(fig):
    """Convierte una figura Plotly a JSON para incrustar en HTML."""
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)


def _clasificar_columnas(df):
    """Separa columnas numericas, categoricas y tipo fecha."""
    numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    categoricas = df.select_dtypes(exclude=[np.number]).columns.tolist()
    # Detectar fechas
    fechas = []
    for col in df.columns:
        if df[col].dtype == "object" and df[col].nunique() > 10:
            try:
                pd.to_datetime(df[col], format="mixed")
                fechas.append(col)
            except (ValueError, TypeError):
                pass
    return numericas, categoricas, fechas


# ---------------------------------------------------------------------------
# 1. HISTOGRAMA INTERACTIVO
# ---------------------------------------------------------------------------
def histograma(df, col):
    """Histograma interactivo con Plotly para una columna numerica."""
    fig = px.histogram(
        df, x=col, nbins=30,
        title=f"Distribucion de {col}",
        labels={col: col},
        color_discrete_sequence=["#3366CC"],
    )
    fig.update_layout(
        bargap=0.05,
        xaxis_title=col,
        yaxis_title="Frecuencia",
        template="plotly_white",
        height=350,
    )
    return _fig_to_json(fig)


def todos_histogramas(df, numericas):
    """Genera histogramas para todas las columnas numericas en una grilla."""
    if not numericas:
        return None
    n = len(numericas)
    cols = 3
    filas = (n + cols - 1) // cols
    fig = make_subplots(rows=filas, cols=cols, subplot_titles=numericas)
    for i, col in enumerate(numericas):
        fila = i // cols + 1
        columna = i % cols + 1
        fig.add_trace(
            go.Histogram(x=df[col].dropna(), name=col, marker_color="#3366CC"),
            row=fila, col=columna,
        )
    fig.update_layout(
        height=filas * 300,
        title_text="Histogramas Interactivos",
        showlegend=False,
        template="plotly_white",
    )
    return _fig_to_json(fig)


# ---------------------------------------------------------------------------
# 2. BOXPLOT
# ---------------------------------------------------------------------------
def boxplot_col(df, col):
    """Boxplot para una columna numerica."""
    fig = px.box(
        df, y=col,
        title=f"Boxplot de {col}",
        color_discrete_sequence=["#3366CC"],
    )
    fig.update_layout(
        template="plotly_white",
        height=400,
        yaxis_title=col,
    )
    return _fig_to_json(fig)


def todos_boxplots(df, numericas):
    """Boxplots de todas las columnas numericas."""
    if not numericas:
        return None
    n = len(numericas)
    cols = 3
    filas = (n + cols - 1) // cols
    fig = make_subplots(rows=filas, cols=cols, subplot_titles=numericas)
    for i, col in enumerate(numericas):
        fila = i // cols + 1
        columna = i % cols + 1
        fig.add_trace(
            go.Box(y=df[col].dropna(), name=col, marker_color="#3366CC"),
            row=fila, col=columna,
        )
    fig.update_layout(
        height=filas * 300,
        title_text="Boxplots Interactivos",
        showlegend=False,
        template="plotly_white",
    )
    return _fig_to_json(fig)


# ---------------------------------------------------------------------------
# 3. MATRIZ DE CORRELACION (HEATMAP)
# ---------------------------------------------------------------------------
def heatmap_correlacion(df, numericas):
    """Heatmap de correlacion interactivo."""
    if len(numericas) < 2:
        return None
    corr = df[numericas].corr(numeric_only=True)
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
        aspect="auto",
        title="Matriz de Correlacion Interactiva",
        labels={"color": "Correlacion"},
    )
    fig.update_layout(
        height=600,
        template="plotly_white",
    )
    return _fig_to_json(fig)


# ---------------------------------------------------------------------------
# 4. SCATTER MATRIX (SPLOM)
# ---------------------------------------------------------------------------
def scatter_matrix(df, numericas, color_col=None):
    """Matriz de dispersion interactiva."""
    if len(numericas) < 2:
        return None
    cols = numericas[:6]
    kwargs = {
        "dimensions": cols,
        "title": "Matriz de Dispersion (primeras 6 variables)",
        "template": "plotly_white",
    }
    if color_col and color_col in df.columns:
        kwargs["color"] = color_col
    fig = px.scatter_matrix(df, **kwargs)
    fig.update_layout(height=700)
    return _fig_to_json(fig)


# ---------------------------------------------------------------------------
# 5. GRAFICO DE BARRAS (CATEGORICAS)
# ---------------------------------------------------------------------------
def barras_categorica(df, col):
    """Grafico de barras para una columna categorica."""
    conteo = df[col].value_counts().reset_index()
    conteo.columns = [col, "conteo"]
    fig = px.bar(
        conteo, x=col, y="conteo",
        title=f"Distribucion de {col}",
        text_auto=True,
        color=col,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(
        xaxis_title=col,
        yaxis_title="Frecuencia",
        template="plotly_white",
        height=400,
        showlegend=False,
    )
    return _fig_to_json(fig)


# ---------------------------------------------------------------------------
# 6. SCATTER 2D (RELACION ENTRE DOS VARIABLES)
# ---------------------------------------------------------------------------
def scatter_2d(df, x_col, y_col, color_col=None):
    """Grafico de dispersion entre dos variables."""
    kwargs = {
        "x": x_col,
        "y": y_col,
        "title": f"{y_col} vs {x_col}",
        "template": "plotly_white",
        "height": 500,
        "trendline": "ols",
    }
    if color_col and color_col in df.columns:
        kwargs["color"] = color_col
    fig = px.scatter(df, **kwargs)
    return _fig_to_json(fig)


# ---------------------------------------------------------------------------
# 7. DASHBOARD COMPLETO
# ---------------------------------------------------------------------------
def dashboard_completo(df, nombre_dataset=""):
    """Genera todos los graficos del dashboard y devuelve un dict con JSON."""
    numericas, categoricas, fechas = _clasificar_columnas(df)

    graficos = {
        "histogramas": todos_histogramas(df, numericas),
        "boxplots": todos_boxplots(df, numericas),
        "heatmap": heatmap_correlacion(df, numericas),
        "scatter_matrix": scatter_matrix(df, numericas, color_col=categoricas[0] if categoricas else None),
    }

    # Scatter individual (primeras 2 numericas)
    if len(numericas) >= 2:
        color = categoricas[0] if categoricas else None
        graficos["scatter_principal"] = scatter_2d(df, numericas[0], numericas[1], color)
    else:
        graficos["scatter_principal"] = None

    # Categoricas (primeras 4)
    graficos["categoricas"] = {}
    for col in categoricas[:4]:
        graficos["categoricas"][col] = barras_categorica(df, col)

    # Variables disponibles para selector
    graficos["numericas"] = numericas
    graficos["categoricas_keys"] = categoricas
    graficos["fechas"] = fechas
    graficos["nombre"] = nombre_dataset

    return graficos
