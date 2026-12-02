"""
config.py — Configuración de la NOM-035-STPS-2018, Guía de Referencia III
==========================================================================
Define los ítems directos/inversos, escalas de ponderación, dominios
y categorías de riesgo según las Tablas 5, 6 y el Numeral III.3c.
"""

# ─────────────────────────────────────────────────────────────────────────────
# ÍTEMS POR TIPO DE PUNTUACIÓN
# Fuente: Tablas 5 y 6 — Guía de Referencia III
# ─────────────────────────────────────────────────────────────────────────────

# Ítems directos: mayor frecuencia → mayor riesgo (puntuación directa 0→4)
ITEMS_DIRECTOS = [
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
    11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
    21, 22, 23, 26, 27, 28, 29, 30, 31, 32,
    33, 34, 35, 36, 37, 38, 39, 40, 44, 45,
    46, 47, 48, 49, 50, 51, 52, 53, 54, 55,
    56, 57, 58, 59, 60, 61, 62, 63, 64, 65,
    66, 67, 68, 69, 70, 71, 72,
]

# Ítems inversos: mayor frecuencia → MENOR riesgo (puntuación invertida: 0→4 se convierte en 4→0)
ITEMS_INVERSOS = [
    24, 25, 41, 42, 43,
]

# ─────────────────────────────────────────────────────────────────────────────
# ESCALAS DE PONDERACIÓN
# Fuente: Tabla 5 (directa) y Tabla 6 (inversa) — Guía de Referencia III
# ─────────────────────────────────────────────────────────────────────────────

# Escala directa: Siempre(4), Casi siempre(3), Algunas veces(2), Casi nunca(1), Nunca(0)
ESCALA_DIRECTA = {
    4: 4,  # Siempre
    3: 3,  # Casi siempre
    2: 2,  # Algunas veces
    1: 1,  # Casi nunca
    0: 0,  # Nunca
}

# Escala inversa: Nunca(4), Casi nunca(3), Algunas veces(2), Casi siempre(1), Siempre(0)
ESCALA_INVERSA = {
    4: 0,  # Siempre      → 0
    3: 1,  # Casi siempre → 1
    2: 2,  # Algunas veces → 2
    1: 3,  # Casi nunca   → 3
    0: 4,  # Nunca        → 4
}

# ─────────────────────────────────────────────────────────────────────────────
# DOMINIOS / CATEGORÍAS DE FACTORES
# Fuente: Anexo de la NOM-035-STPS-2018
# ─────────────────────────────────────────────────────────────────────────────
DOMINIOS = {
    "Ambiente de trabajo": list(range(1, 8)),           # P1–P7
    "Factores propios de la actividad": list(range(8, 23)),  # P8–P22
    "Organización del tiempo de trabajo": list(range(23, 31)),  # P23–P30
    "Liderazgo y relaciones en el trabajo": list(range(31, 59)),  # P31–P58
    "Entorno organizacional": list(range(59, 73)),       # P59–P72
}

# ─────────────────────────────────────────────────────────────────────────────
# CATEGORÍAS DE RIESGO
# Fuente: Numeral III.3c — Guía de Referencia III
# ─────────────────────────────────────────────────────────────────────────────
CATEGORIAS_RIESGO = [
    {
        "etiqueta": "Nulo o despreciable",
        "clave": "nulo",
        "limite_inf": 0,
        "limite_sup": 50,       # C_final < 50
        "descripcion": "El riesgo resulta despreciable. No se requieren acciones.",
        "color": "#059669",     # verde
        "badge_class": "badge-nulo",
    },
    {
        "etiqueta": "Bajo",
        "clave": "bajo",
        "limite_inf": 50,
        "limite_sup": 75,       # 50 ≤ C_final < 75
        "descripcion": "Riesgo bajo. Se requieren acciones de mejora.",
        "color": "#2563EB",     # azul
        "badge_class": "badge-bajo",
    },
    {
        "etiqueta": "Medio",
        "clave": "medio",
        "limite_inf": 75,
        "limite_sup": 99,       # 75 ≤ C_final < 99
        "descripcion": "Riesgo medio. Se requieren revisiones y acciones preventivas.",
        "color": "#D97706",     # ámbar
        "badge_class": "badge-medio",
    },
    {
        "etiqueta": "Alto",
        "clave": "alto",
        "limite_inf": 99,
        "limite_sup": 140,      # 99 ≤ C_final < 140
        "descripcion": "Riesgo alto. Se requieren acciones correctivas urgentes.",
        "color": "#EA580C",     # naranja
        "badge_class": "badge-alto",
    },
    {
        "etiqueta": "Muy alto",
        "clave": "muyalto",
        "limite_inf": 140,
        "limite_sup": float("inf"),  # C_final ≥ 140
        "descripcion": "Riesgo muy alto. Se requieren acciones inmediatas y exhaustivas.",
        "color": "#DC2626",     # rojo
        "badge_class": "badge-muyalto",
    },
]

# Mapa rápido de etiqueta → color para gráficos
COLOR_RIESGO = {cat["etiqueta"]: cat["color"] for cat in CATEGORIAS_RIESGO}
