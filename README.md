# ProyectoEDA

Plataforma de Análisis Exploratorio de Datos construida con Django, Pandas, Polars y Plotly. Permite cargar datasets CSV, Excel y ejecutar análisis estadísticos, visualizaciones interactivas y benchmarks de rendimiento entre motores EDA.

## Habilidades demostradas

| Habilidad | Implementación |
|-----------|---------------|
| **Python** | Backend completo con tipado moderno |
| **Django** | ORM, formularios con validación, vistas basadas en clases y funciones, templates, URL routing |
| **Pandas** | Motor EDA completo: estadísticas descriptivas, correlaciones, detección de outliers, análisis de nulos |
| **Polars** | Mismo análisis EDA optimizado para grandes volúmenes de datos |
| **Benchmarking** | Comparación en tiempo real de 9 operaciones: Pandas vs Polars |
| **Visualización** | Plotly interactivo: histogramas, boxplots, heatmaps, scatter matrix, barras categóricas, scatter 2D con OLS |
| **HTML/CSS/JS** | Templates con Bootstrap 5, Plotly.js, selectores dinámicos vía API JSON |
| **ETL** | Carga, validación y transformación automática de CSVs |
| **SQL** | Django ORM + migraciones + consultas |

## Estructura del proyecto

```
EDA_PROYECTO/
├── config/                 # Configuración Django
├── core/                   # Página principal
├── datasets/               # Modelo Dataset + carga de CSVs
│   └── models.py           # FileField, validación, metadata automática
├── analysis/               # Motores EDA
│   ├── utils/
│   │   ├── pandas_eda.py   # 10 funciones de análisis + 4 charts (Pandas)
│   │   ├── polars_eda.py   # 10 funciones de análisis + 4 charts (Polars)
│   │   └── benchmark.py    # 9 operaciones: Pandas vs Polars
│   └── templates/          # Reporte EDA + Benchmark
├── dashboards/             # Dashboards interactivos
│   ├── utils/
│   │   └── charts.py       # 8 generadores de gráficos Plotly
│   └── templates/          # Dashboard con 5 pestañas + scatter interactivo
├── data/                   # Dataset de ejemplo
├── templates/              # Base template (Bootstrap 5)
└── static/                 # Archivos estáticos
```

## Requisitos

- Python 3.10+
- pip

## Instalación y uso

```bash
# Clonar el repositorio
git clone https://github.com/DiegioBravo/ProyectoEDA.git
cd ProyectoEDA

# Crear y activar entorno virtual
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # Linux/Mac

# Instalar dependencias
pip install -r requirements.txt

# Migrar base de datos
python manage.py migrate

# Iniciar servidor
python manage.py runserver
```

Abrir http://127.0.0.1:8000

## Dataset de ejemplo

`data/pacientes_salud.csv` — 5000 registros simulados de pacientes con variables clínicas:

- Edad, Género, IMC, Presión arterial, Colesterol, Glucosa, Frecuencia cardíaca, Nivel de actividad, Fuma, Consumo alcohol, Riesgo cardíaco, Calidad sueño, Estrés

Ideal para practicar EDA en un contexto de salud similar al de una IPS o aseguradora.

## Funcionalidades

1. **Carga de datasets** — Subir CSV con validación de formato y cálculo automático de dimensiones
2. **EDA con Pandas** — Clasificación de columnas, estadísticas descriptivas, nulos, correlaciones, outliers, histogramas, boxplots, heatmaps, pairplots
3. **EDA con Polars** — Mismo análisis, optimizado para grandes datasets
4. **Benchmark** — Comparación de velocidad Pandas vs Polars en 9 operaciones (lectura, estadísticas, filtros, agrupaciones, etc.)
5. **Dashboards interactivos** — 5 pestañas: histogramas, boxplots, correlaciones, scatter matrix, barras categóricas + scatter 2D con tendencia OLS y selectores de ejes
6. **API JSON** — Endpoint `/dashboards/scatter/<id>/` para scatter interactivo

## Stack

- **Backend:** Django 6.0, Python 3.12
- **Análisis:** Pandas 3.0, Polars 1.42, NumPy 2.5, SciPy 1.18, Statsmodels 0.14
- **Visualización:** Plotly 6.9, Matplotlib 3.11, Seaborn 0.13
- **Frontend:** Bootstrap 5, Plotly.js
