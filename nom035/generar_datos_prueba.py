"""
generar_datos_prueba.py — Script para generar datos de prueba realistas
=======================================================================
Genera un archivo Excel con respuestas simuladas para probar la aplicación
NOM-035-STPS-2018.

Uso:
    python generar_datos_prueba.py
    python generar_datos_prueba.py --trabajadores 150 --seed 123
"""

import argparse
import numpy as np
import pandas as pd

# ─────────────────────────────────────────────────────────────────────────────
# Configuración de perfiles de riesgo
# ─────────────────────────────────────────────────────────────────────────────
PERFILES = {
    "bajo":    {"media": 1.0, "std": 0.5, "proporcion": 0.30},
    "medio":   {"media": 1.8, "std": 0.6, "proporcion": 0.35},
    "alto":    {"media": 2.5, "std": 0.5, "proporcion": 0.20},
    "muyalto": {"media": 3.3, "std": 0.4, "proporcion": 0.15},
}

AREAS = ["Administración", "Producción", "Ventas", "Recursos Humanos", "TI", "Finanzas"]


def generar_datos(n_trabajadores: int = 100, seed: int = 42) -> pd.DataFrame:
    """Genera un DataFrame con respuestas simuladas."""
    rng = np.random.default_rng(seed)
    filas = []

    # Distribución de perfiles
    nombres_perfiles = list(PERFILES.keys())
    proporciones = [PERFILES[p]["proporcion"] for p in nombres_perfiles]
    perfiles_asignados = rng.choice(nombres_perfiles, size=n_trabajadores, p=proporciones)

    for i in range(1, n_trabajadores + 1):
        perfil = PERFILES[perfiles_asignados[i - 1]]
        fila = {
            "ID": f"EMP-{i:04d}",
            "Area": rng.choice(AREAS),
        }
        # Generar respuestas para P1-P72 según el perfil
        for j in range(1, 73):
            valor = rng.normal(perfil["media"], perfil["std"])
            valor = int(np.clip(round(valor), 0, 4))
            fila[f"P{j}"] = valor

        filas.append(fila)

    return pd.DataFrame(filas)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generador de datos de prueba NOM-035")
    parser.add_argument("--trabajadores", type=int, default=120, help="Número de trabajadores")
    parser.add_argument("--seed", type=int, default=42, help="Semilla aleatoria")
    parser.add_argument("--salida", type=str, default="datos_prueba.xlsx", help="Nombre del archivo")
    args = parser.parse_args()

    df = generar_datos(args.trabajadores, args.seed)
    df.to_excel(args.salida, index=False)
    print(f"✅ Datos generados: {args.trabajadores} trabajadores → {args.salida}")
    print(f"   Columnas: {list(df.columns[:5])} ... P72")
    print(f"   Primeras filas:\n{df.head(3).to_string()}")
