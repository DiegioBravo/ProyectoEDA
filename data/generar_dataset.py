import pandas as pd
import numpy as np

np.random.seed(42)
n = 5000

edad = np.random.randint(18, 90, n)
presion_sistolica = np.random.randint(100, 180, n)
colesterol_total = np.random.randint(130, 280, n)
glucosa = np.round(np.random.normal(100, 25, n), 0).astype(int)
fumador = np.random.choice([0, 1], n, p=[0.75, 0.25])
imc = np.round(np.random.normal(27, 5, n), 1)

riesgo_cardiaco = (
    (edad > 55) * 0.3
    + (presion_sistolica > 140) * 0.25
    + (colesterol_total > 240) * 0.2
    + (glucosa > 126) * 0.15
    + fumador * 0.2
    + (imc > 30) * 0.15
)
riesgo_cardiaco = np.where(riesgo_cardiaco > 0.5, 1, 0)

df = pd.DataFrame(
    {
        "edad": edad,
        "genero": np.random.choice(["M", "F"], n, p=[0.48, 0.52]),
        "imc": imc,
        "presion_sistolica": presion_sistolica,
        "presion_diastolica": np.random.randint(60, 110, n),
        "colesterol_total": colesterol_total,
        "colesterol_ldl": np.random.randint(60, 190, n),
        "colesterol_hdl": np.random.randint(20, 80, n),
        "glucosa": glucosa,
        "hemoglobina": np.round(np.random.normal(14, 1.5, n), 1),
        "fumador": fumador,
        "actividad_fisica": np.random.choice(
            ["sedentario", "moderado", "activo"], n, p=[0.4, 0.35, 0.25]
        ),
        "hospitalizaciones_previas": np.random.poisson(0.5, n),
        "riesgo_cardiaco": riesgo_cardiaco,
    }
)

df.loc[np.random.choice(n, 50), "colesterol_hdl"] = None
df.loc[np.random.choice(n, 30), "hemoglobina"] = None

df.to_csv("data/pacientes_salud.csv", index=False)

print(f"Dataset creado: {len(df)} filas, {len(df.columns)} columnas")
print("Columnas:", list(df.columns))
print("Nulos por columna:")
print(df.isnull().sum())
print(
    f"Riesgo cardiaco: {df['riesgo_cardiaco'].mean()*100:.1f}% de pacientes en riesgo"
)
