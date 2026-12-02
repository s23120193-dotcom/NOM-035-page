# 🏢 NOM-035-STPS-2018 — Evaluador Automatizado

Aplicación web en **Streamlit** para la evaluación automatizada de Factores de Riesgo Psicosocial conforme a la **NOM-035-STPS-2018**, Guía de Referencia III (centros de trabajo con más de 50 trabajadores).

---

## 🚀 Instalación y Ejecución

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar la aplicación

```bash
streamlit run app.py
```

La aplicación abrirá en `http://localhost:8501`

---

## 📂 Estructura del Proyecto

```
nom035/
├── app.py                  # Aplicación principal Streamlit
├── config.py               # Configuración: ítems, escalas, dominios, rangos de riesgo
├── logic.py                # Lógica de negocio (pura, sin dependencias de Streamlit)
├── ui_helpers.py           # Componentes de interfaz (gráficos, tablas, descargas)
├── generar_datos_prueba.py # Script para generar datos de prueba
├── requirements.txt        # Dependencias Python
└── README.md               # Este archivo
```

---

## 📋 Formato del Archivo Excel

El archivo `.xlsx` debe tener:

| Columna | Descripción | Requerida |
|---------|-------------|-----------|
| `ID`    | Identificador del trabajador | Opcional |
| `Area`  | Área o departamento | Opcional |
| `P1` a `P72` | Respuestas a los 72 ítems del cuestionario | **Obligatoria** |

### Escala de respuestas (Likert)

| Valor | Significado |
|-------|-------------|
| `0`   | Nunca |
| `1`   | Casi nunca |
| `2`   | Algunas veces |
| `3`   | Casi siempre |
| `4`   | Siempre |

---

## 🔢 Lógica de Evaluación

### Tamaño de Muestra

- Si **N ≤ 50**: Muestra = 100% (N trabajadores)
- Si **N > 50**: Se aplica la **Ecuación 1 — Guía III**:

```
n = (0.9604 × N) / (0.0025 × (N − 1) + 0.9604)
```

### Ponderación de Ítems

| Tipo de Ítem | Ítems | Regla |
|---|---|---|
| **Directos** | P1-P23, P26-P40, P44-P72 | Mayor frecuencia → mayor puntaje (0→4) |
| **Inversos** | P24, P25, P41, P42, P43 | Mayor frecuencia → menor puntaje (4→0) |

### Clasificación de Riesgo (Numeral III.3c)

| Rango de C_final | Nivel de Riesgo |
|---|---|
| C_final < 50 | 🟢 Nulo o despreciable |
| 50 ≤ C_final < 75 | 🔵 Bajo |
| 75 ≤ C_final < 99 | 🟡 Medio |
| 99 ≤ C_final < 140 | 🟠 Alto |
| C_final ≥ 140 | 🔴 Muy alto |

---

## 🧪 Generar Datos de Prueba

```bash
# Generar 120 trabajadores (por defecto)
python generar_datos_prueba.py

# Personalizar
python generar_datos_prueba.py --trabajadores 200 --seed 99 --salida mi_prueba.xlsx
```

---

## 📦 Dependencias

```
streamlit>=1.32.0
pandas>=2.0.0
openpyxl>=3.1.0
plotly>=5.18.0
```

---

## 📚 Referencias

- NOM-035-STPS-2018 — Diario Oficial de la Federación
- Guía de Referencia III: Identificación y análisis de los factores de riesgo psicosocial
- STPS: Secretaría del Trabajo y Previsión Social
