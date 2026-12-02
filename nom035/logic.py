"""
logic.py — Lógica de negocio para la evaluación NOM-035-STPS-2018
==================================================================
Funciones puras para:
  · Cálculo del tamaño de muestra (Ecuación 1, Guía III)
  · Validación de columnas del DataFrame
  · Ponderación de respuestas (ítems directos e inversos)
  · Cálculo del puntaje por trabajador
  · Clasificación del nivel de riesgo
  · Procesamiento completo del DataFrame
  · Generación del resumen de riesgo
"""

import math
import pandas as pd
from config import ITEMS_DIRECTOS, ITEMS_INVERSOS, ESCALA_DIRECTA, ESCALA_INVERSA, CATEGORIAS_RIESGO, DOMINIOS


# ─────────────────────────────────────────────────────────────────────────────
# 1. CÁLCULO DEL TAMAÑO DE MUESTRA
# ─────────────────────────────────────────────────────────────────────────────

def calcular_muestra(N: int) -> tuple[int, str]:
    """
    Calcula el tamaño mínimo de muestra según la Guía de Referencia III.

    Args:
        N (int): Número total de trabajadores.

    Returns:
        tuple: (n_muestra: int, formula_usada: str)
    """
    if N <= 0:
        raise ValueError("N debe ser un número entero positivo.")

    if N <= 50:
        # Se toma el 100% de los trabajadores
        return N, "100% de la plantilla (N ≤ 50)"
    else:
        # Ecuación 1 — Guía de Referencia III
        # n = (0.9604 * N) / (0.0025 * (N - 1) + 0.9604)
        numerador = 0.9604 * N
        denominador = 0.0025 * (N - 1) + 0.9604
        n = numerador / denominador
        n_redondeado = math.ceil(n)  # Redondear al entero más cercano (hacia arriba)
        return n_redondeado, "Ecuación 1 — Guía de Referencia III"


# ─────────────────────────────────────────────────────────────────────────────
# 2. VALIDACIÓN DE COLUMNAS
# ─────────────────────────────────────────────────────────────────────────────

def detectar_formato_google_forms(df: pd.DataFrame) -> bool:
    """Detecta si el archivo viene de Google Forms (columnas con texto largo de preguntas)."""
    if len(df.columns) == 0:
        return False
    primera = str(df.columns[0]).strip().lower()
    return "marca temporal" in primera or "timestamp" in primera


def convertir_respuesta_texto(valor) -> int:
    """
    Convierte respuestas de texto a número:
      Sí / Si / Yes → 1
      No             → 0
      Nunca          → 0, Casi nunca → 1, Algunas veces → 2,
      Casi siempre   → 3, Siempre → 4
    """
    if pd.isna(valor):
        return 0
    if isinstance(valor, (int, float)):
        return max(0, min(4, int(valor)))
    v = str(valor).strip().lower()
    mapa = {
        "sí": 1, "si": 1, "yes": 1,
        "no": 0,
        "nunca": 0,
        "casi nunca": 1,
        "algunas veces": 2,
        "algunas vecss": 2,
        "a veces": 2,
        "algunas veces, nunca": 2,
        "casi siempre": 3,
        "siempre": 4,
    }
    return mapa.get(v, 0)


def normalizar_google_forms(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte un DataFrame de Google Forms al formato estándar P1-P72.
    Omite la primera columna (Marca temporal), descarta filas vacías o de
    leyenda al final de la hoja, y renombra las preguntas como P1, P2...
    """
    df = df.copy()
    primera_col = df.iloc[:, 0].astype(str).str.strip().str.lower()
    leyenda = {"siempre", "casi siempre", "algunas veces", "casi nunca", "nunca"}
    es_leyenda = primera_col.isin(leyenda)
    respuestas = df.iloc[:, 1:]
    sin_respuestas = respuestas.isna().all(axis=1)
    respuestas = respuestas.loc[~(es_leyenda | sin_respuestas)].copy()

    nuevos_nombres = [f"P{i + 1}" for i in range(len(respuestas.columns))]
    respuestas.columns = nuevos_nombres
    for col in respuestas.columns:
        respuestas[col] = respuestas[col].apply(convertir_respuesta_texto)
    return respuestas.reset_index(drop=True)


def validar_columnas(df: pd.DataFrame) -> tuple[bool, list[str], list[str]]:
    """
    Verifica que el DataFrame tenga columnas P1-P72.
    Si detecta formato Google Forms, lo normaliza automáticamente.
    Acepta archivos parciales (menos de 72 preguntas) con advertencia.

    Returns:
        tuple: (es_valido: bool, columnas_faltantes: list, preguntas_encontradas: list)
    """
    columnas_esperadas = [f"P{i}" for i in range(1, 73)]

    # ── Detectar y normalizar formato Google Forms ────────────────────────────
    if detectar_formato_google_forms(df):
        df_norm = normalizar_google_forms(df)
        # Reemplazar filas y columnas in-place sin conservar encabezados de texto largos
        df.drop(df.index[len(df_norm):], inplace=True)
        df.reset_index(drop=True, inplace=True)
        for col in list(df.columns):
            df.drop(columns=[col], inplace=True)
        for col in df_norm.columns:
            df[col] = df_norm[col].values

    # ── Normalización estándar (strip + mayúsculas) ───────────────────────────
    df.columns = [str(c).strip().upper() for c in df.columns]

    columnas_encontradas = set(df.columns)
    preguntas_encontradas = [col for col in columnas_esperadas if col in columnas_encontradas]
    columnas_faltantes    = [col for col in columnas_esperadas if col not in columnas_encontradas]

    # Válido si hay AL MENOS 1 pregunta (archivos parciales permitidos)
    es_valido = len(preguntas_encontradas) > 0

    return es_valido, columnas_faltantes, preguntas_encontradas


# ─────────────────────────────────────────────────────────────────────────────
# 3. PONDERACIÓN DE UNA RESPUESTA
# ─────────────────────────────────────────────────────────────────────────────

def puntuar_respuesta(numero_pregunta: int, valor_respuesta) -> int:
    """
    Convierte la respuesta de un ítem al puntaje ponderado según su tipo.

    Args:
        numero_pregunta (int): Número del ítem (1-72).
        valor_respuesta: Valor de la respuesta (0-4). Se convierte a entero.

    Returns:
        int: Puntaje ponderado (0-4).
    """
    try:
        val = int(valor_respuesta)
    except (ValueError, TypeError):
        # Si la respuesta no es numérica, se trata como 0
        return 0

    # Clampear al rango válido
    val = max(0, min(4, val))

    if numero_pregunta in ITEMS_INVERSOS:
        return ESCALA_INVERSA.get(val, 0)
    else:
        # Por defecto se usa escala directa (incluye todos los ítems directos)
        return ESCALA_DIRECTA.get(val, val)


# ─────────────────────────────────────────────────────────────────────────────
# 4. CÁLCULO DEL PUNTAJE POR TRABAJADOR
# ─────────────────────────────────────────────────────────────────────────────

def calcular_puntaje_trabajador(fila: pd.Series, preguntas: list[str]) -> int:
    """
    Calcula la Calificación Final (C_final) de un trabajador.

    Args:
        fila (pd.Series): Fila del DataFrame con las respuestas.
        preguntas (list): Lista de columnas de preguntas (e.g. ['P1','P2',...]).

    Returns:
        int: C_final — suma total de puntajes ponderados.
    """
    total = 0
    for pregunta in preguntas:
        num_pregunta = int(pregunta[1:])  # Extraer número: "P23" → 23
        valor = fila.get(pregunta, 0)
        total += puntuar_respuesta(num_pregunta, valor)
    return total


# ─────────────────────────────────────────────────────────────────────────────
# 5. CLASIFICACIÓN DEL NIVEL DE RIESGO
# ─────────────────────────────────────────────────────────────────────────────

def clasificar_riesgo(c_final: float) -> dict:
    """
    Clasifica el nivel de riesgo según el Numeral III.3c de la Guía III.

    Args:
        c_final (float): Calificación final del cuestionario.

    Returns:
        dict: Categoría de riesgo completa (etiqueta, color, descripción, etc.)
    """
    for categoria in CATEGORIAS_RIESGO:
        if categoria["limite_inf"] <= c_final < categoria["limite_sup"]:
            return categoria

    # Fallback — no debería ocurrir si los rangos están bien definidos
    return CATEGORIAS_RIESGO[-1]


# ─────────────────────────────────────────────────────────────────────────────
# 6. PROCESAMIENTO COMPLETO DEL DATAFRAME
# ─────────────────────────────────────────────────────────────────────────────

def procesar_dataframe(df: pd.DataFrame, preguntas: list[str]) -> pd.DataFrame:
    """
    Aplica el proceso completo de ponderación, suma y clasificación a todos
    los registros del DataFrame.

    Args:
        df (pd.DataFrame): DataFrame con las respuestas crudas.
        preguntas (list): Columnas de preguntas válidas encontradas.

    Returns:
        pd.DataFrame: DataFrame enriquecido con columnas:
            · C_final       — Calificación total ponderada
            · Nivel_Riesgo  — Etiqueta del nivel de riesgo
            · Color_Riesgo  — Código hexadecimal del color para gráficos
            · [dominio_X]   — Puntaje parcial por dominio
    """
    df = df.copy()

    # Convertir columnas de preguntas a numérico (NaN → 0)
    for col in preguntas:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    # Calcular puntaje total
    df["C_final"] = df.apply(
        lambda row: calcular_puntaje_trabajador(row, preguntas), axis=1
    )

    # Clasificar riesgo
    df["Nivel_Riesgo"] = df["C_final"].apply(lambda x: clasificar_riesgo(x)["etiqueta"])
    df["Color_Riesgo"] = df["C_final"].apply(lambda x: clasificar_riesgo(x)["color"])

    # Calcular puntaje por dominio (si las preguntas del dominio están disponibles)
    for nombre_dominio, nums_items in DOMINIOS.items():
        cols_dominio = [f"P{n}" for n in nums_items if f"P{n}" in preguntas]
        if cols_dominio:
            df[f"Dom_{nombre_dominio[:20]}"] = df.apply(
                lambda row: sum(
                    puntuar_respuesta(int(c[1:]), row.get(c, 0)) for c in cols_dominio
                ),
                axis=1,
            )

    return df


# ─────────────────────────────────────────────────────────────────────────────
# 7. RESUMEN DE RIESGO
# ─────────────────────────────────────────────────────────────────────────────

def resumen_riesgo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Genera una tabla resumen con la distribución de los niveles de riesgo.

    Args:
        df (pd.DataFrame): DataFrame procesado (debe tener columna 'Nivel_Riesgo').

    Returns:
        pd.DataFrame: Tabla con columnas: Nivel_Riesgo, Conteo, Porcentaje.
    """
    orden = [cat["etiqueta"] for cat in CATEGORIAS_RIESGO]
    colores = {cat["etiqueta"]: cat["color"] for cat in CATEGORIAS_RIESGO}

    conteos = df["Nivel_Riesgo"].value_counts().reindex(orden, fill_value=0).reset_index()
    conteos.columns = ["Nivel_Riesgo", "Conteo"]
    conteos["Porcentaje"] = (conteos["Conteo"] / len(df) * 100).round(1)
    conteos["Color"] = conteos["Nivel_Riesgo"].map(colores)

    return conteos
