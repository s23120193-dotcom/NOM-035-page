"""
NOM-035-STPS-2018 — Evaluador Automatizado
Guía de Referencia III · Centros de trabajo con más de 50 trabajadores
"""

import io
import streamlit as st
import pandas as pd
import numpy as np

from logic import calcular_muestra, validar_columnas, procesar_dataframe, resumen_riesgo
from ui_helpers import (
    render_risk_summary,
    render_charts,
    render_table,
    render_downloads,
)

# ── Página ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NOM-035 · Evaluador",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, .stApp { font-family: 'Inter', sans-serif; }
/* Mantener fuente de iconos Material Symbols intacta */
[data-testid="stIconMaterial"],
[translate="no"] {
    font-family: "Material Symbols Rounded", "Material Icons", sans-serif !important;
}

/* ── Ocultar elementos de Streamlit ── */
header[data-testid="stHeader"] { display: none !important; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stToolbar"],
[data-testid="stDecoration"],
.stDeployButton { display: none !important; }
[data-testid="toastContainer"],
[class*="toast"], [class*="Toast"],
div[class*="SkillsInstall"],
div[class*="skillsBanner"] { display: none !important; }

/* ── Fondo general y color de texto negro ── */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: #F3F4F6 !important;
    color: #111827 !important;
}
[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] span {
    color: #111827;
}

/* ── Sidebar verde ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #3DA80E 0%, #2E8B09 100%) !important;
    min-width: 200px !important;
    max-width: 200px !important;
}
[data-testid="stSidebar"] * { color: #FFFFFF !important; }
[data-testid="collapsedControl"] { display: none !important; }
[data-testid="stSidebarContent"] { padding: 0 !important; }

/* ── Área principal ── */
.block-container {
    padding: 1.5rem 2rem 3rem 2rem !important;
    max-width: 100% !important;
}

/* ── Tarjetas blancas reales (st.container con key) ── */
.st-key-card_paso1,
.st-key-card_paso2,
.st-key-card_paso3 {
    background: #FFFFFF !important;
    border: 1px solid #E5E7EB !important;
    border-radius: 16px !important;
    padding: 1.6rem 2rem !important;
    margin-bottom: 1.2rem !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06) !important;
}

/* ── Pill de paso ── */
.paso-pill {
    display: inline-block;
    background: #E8F5E0;
    color: #2E8B09 !important;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    margin-bottom: 0.65rem;
    letter-spacing: 0.03em;
}

/* ── Títulos de sección ── */
.card-title {
    font-size: 1.35rem;
    font-weight: 700;
    color: #111827 !important;
    margin: 0 0 0.3rem 0;
}
.card-desc {
    font-size: 0.84rem;
    color: #4B5563 !important;
    margin: 0 0 1.2rem 0;
}

/* ── Métricas verdes (Paso 1) ── */
.metric-green {
    background: #E8F5E0;
    border-radius: 12px;
    padding: 1.1rem 1.2rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.metric-green .icon-wrap {
    font-size: 1.8rem;
    line-height: 1;
}
.metric-green .metric-label {
    font-size: 0.72rem;
    color: #4B7A2A !important;
    font-weight: 600;
    margin-bottom: 0.2rem;
}
.metric-green .metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: #111827 !important;
    line-height: 1;
}
.metric-green .metric-sub {
    font-size: 0.72rem;
    color: #2E8B09 !important;
    font-weight: 600;
    margin-top: 0.25rem;
}

/* ── Input numérico ── */
input[type="number"] {
    background: #FFFFFF !important;
    border: 1.5px solid #D1D5DB !important;
    border-radius: 10px !important;
    color: #111827 !important;
    font-size: 1.6rem !important;
    font-weight: 700 !important;
    padding: 0.6rem 1rem !important;
    width: 100% !important;
}
input[type="number"]:focus {
    border-color: #4CAF1A !important;
    box-shadow: 0 0 0 3px rgba(76,175,26,0.15) !important;
    outline: none !important;
}
[data-testid="stNumberInput"] label,
[data-testid="stNumberInput"] label p {
    color: #111827 !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
}
[data-testid="stNumberInput"] button {
    background: #F9FAFB !important;
    border-color: #D1D5DB !important;
    color: #111827 !important;
}

/* ── Fórmula ── */
.formula-box {
    background: #E8F5E0;
    border-radius: 10px;
    padding: 0.85rem 1.1rem;
    font-size: 0.84rem;
    color: #111827 !important;
    margin-top: 1rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.formula-box code {
    font-family: 'Fira Code', monospace;
    color: #1A5C07 !important;
    background: rgba(255,255,255,0.6);
    padding: 0.15rem 0.4rem;
    border-radius: 4px;
    font-size: 0.88rem;
}

/* ── File uploader ── */
[data-testid="stFileUploaderDropzone"] {
    background: #FFFFFF !important;
    border: 2px dashed #A7D68A !important;
    border-radius: 14px !important;
    padding: 1.8rem 1.5rem !important;
    text-align: center !important;
    transition: border-color 0.2s !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #4CAF1A !important;
    background: #F5FBF0 !important;
}
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] span:not([data-testid="stIconMaterial"]),
[data-testid="stFileUploaderDropzone"] p {
    color: #374151 !important;
    font-size: 0.82rem !important;
    background: transparent !important;
}
/* Estilizar solo el botón Browse files del dropzone (no el botón eliminar del archivo) */
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"] {
    background: #FFFFFF !important;
    border: 1.5px solid #D1D5DB !important;
    border-radius: 8px !important;
    color: #111827 !important;
    padding: 0.45rem 1.1rem !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    width: auto !important;
    display: inline-flex !important;
    align-items: center !important;
    gap: 0.45rem !important;
}
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"]:hover {
    border-color: #4CAF1A !important;
    background: #F5FBF0 !important;
    color: #2E8B09 !important;
}
/* Archivo subido en modo claro con texto negro */
[data-testid="stFileUploaderFile"] {
    background: #F3F4F6 !important;
    border: 1px solid #E5E7EB !important;
    border-radius: 10px !important;
    padding: 0.5rem 0.75rem !important;
}
[data-testid="stFileUploaderFileName"],
[data-testid="stFileUploaderFileData"] small,
[data-testid="stFileUploaderFile"] * {
    color: #111827 !important;
}
[data-testid="stFileUploaderDeleteBtn"] button {
    background: transparent !important;
    color: #4B5563 !important;
    border: none !important;
    width: auto !important;
    padding: 0.2rem !important;
}
[data-testid="stFileUploader"] > label,
[data-testid="stFileUploader"] > div > label { display: none !important; }

/* ── Panel de requisitos ── */
.req-panel {
    background: #F5FBF0;
    border: 1px solid #C5E8A5;
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
.req-panel .req-title {
    font-size: 0.84rem;
    font-weight: 700;
    color: #1A5C07 !important;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.req-panel ul {
    list-style: none;
    padding: 0; margin: 0;
}
.req-panel ul li {
    font-size: 0.8rem;
    color: #111827 !important;
    padding: 0.2rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.req-panel ul li::before {
    content: "✅";
    font-size: 0.75rem;
}

/* ── Botones globales (descarga / primarios) ── */
.stDownloadButton > button,
[data-testid="stBaseButton-primary"] {
    background: #3DA80E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.6rem 1.4rem !important;
    transition: opacity 0.15s !important;
    width: 100% !important;
}
.stDownloadButton > button *,
[data-testid="stBaseButton-primary"] * {
    color: #FFFFFF !important;
}
.stDownloadButton > button:hover,
[data-testid="stBaseButton-primary"]:hover {
    opacity: 0.88 !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 2px solid #E5E7EB !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background: transparent !important;
    color: #6B7280 !important;
    font-size: 0.86rem !important;
    font-weight: 500 !important;
    padding: 0.65rem 1.2rem !important;
    border-bottom: 2px solid transparent !important;
}
[data-testid="stTabs"] [aria-selected="true"],
[data-testid="stTabs"] [aria-selected="true"] p {
    color: #111827 !important;
    font-weight: 600 !important;
    border-bottom: 2px solid #3DA80E !important;
}

/* ── Métricas de Streamlit (Paso 3) — TEXTO NEGRO VISIBLE ── */
[data-testid="stMetric"],
[data-testid="metric-container"] {
    background: #F5FBF0 !important;
    border: 1px solid #C5E8A5 !important;
    border-radius: 12px !important;
    padding: 1rem 1.1rem !important;
}
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] *,
[data-testid="metric-container"] label,
[data-testid="metric-container"] label * {
    color: #374151 !important;
    font-size: 0.74rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #111827 !important;
    font-size: 1.6rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricDelta"],
[data-testid="stMetricDelta"] * {
    font-size: 0.76rem !important;
    color: #166534 !important;
    font-weight: 600 !important;
}

/* ── Tabla y Multiselect ── */
.stDataFrame {
    border: 1px solid #E5E7EB !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}
[data-testid="stDataFrame"] th {
    background: #F9FAFB !important;
    color: #111827 !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
}
[data-testid="stMultiSelect"] [data-baseweb="select"] {
    background: #FFFFFF !important;
    border-color: #D1D5DB !important;
    color: #111827 !important;
    border-radius: 8px !important;
}

/* ── Alertas con texto oscuro ── */
.stAlert,
[data-testid="stAlertContainer"],
[data-testid="stAlertContainer"] p,
[data-testid="stAlertContainer"] span {
    border-radius: 10px !important;
    font-size: 0.85rem !important;
    color: #111827 !important;
}

/* ── Separador ── */
.sep { border: none; border-top: 1px solid #E5E7EB; margin: 0.5rem 0 1.5rem 0; }

/* ── Badge norma ── */
.badge-norma {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: #E8F5E0;
    color: #2E8B09 !important;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 0.4rem 0.9rem;
    border-radius: 999px;
    border: 1px solid #A7D68A;
}

/* ── Header principal ── */
.main-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 1.5rem;
}
.main-header h1 {
    font-size: 2rem !important;
    font-weight: 700 !important;
    color: #111827 !important;
    margin: 0 !important;
    line-height: 1.1 !important;
}
.main-header p {
    color: #4B5563 !important;
    font-size: 0.88rem !important;
    margin: 0.3rem 0 0 0 !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #F3F4F6; }
::-webkit-scrollbar-thumb { background: #D1D5DB; border-radius: 999px; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1.5rem 0.5rem 1rem 0.5rem;">
        <div style="font-size:3rem; margin-bottom:0.5rem;">📋</div>
        <div style="font-size:1.1rem; font-weight:700; color:#fff; letter-spacing:0.05em;">NOM-035</div>
        <hr style="border-color:rgba(255,255,255,0.3); margin:0.8rem 0;">
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="padding:0 0.8rem;">
        <div style="background:rgba(255,255,255,0.2); border-radius:8px; padding:0.6rem 0.9rem;
                    display:flex; align-items:center; gap:0.6rem; margin-bottom:0.4rem;
                    font-size:0.9rem; font-weight:600; color:#fff;">
            🏠 &nbsp;Inicio
        </div>
        <div style="border-radius:8px; padding:0.6rem 0.9rem;
                    display:flex; align-items:center; gap:0.6rem;
                    font-size:0.9rem; color:rgba(255,255,255,0.85);">
            ℹ️ &nbsp;Ayuda
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# CABECERA PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
    <div>
        <h1>Evaluador NOM-035</h1>
        <p>STPS-2018 · Guía de Referencia III</p>
    </div>
    <div class="badge-norma">✅ Cumple con la norma</div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 1 — TAMAÑO DE MUESTRA
# ═══════════════════════════════════════════════════════════════════════════════
with st.container(border=True, key="card_paso1"):
    st.markdown('<span class="paso-pill">Paso 1 de 3</span>', unsafe_allow_html=True)
    st.markdown('<div class="card-title">¿Cuántos trabajadores hay en el centro?</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-desc">Calculamos automáticamente el tamaño mínimo de muestra según la norma.</div>', unsafe_allow_html=True)

    col_input, col_metrics = st.columns([1, 1.5], gap="large")

    with col_input:
        N = st.number_input(
            "Total de trabajadores (N)",
            min_value=1, max_value=100_000,
            value=100, step=1,
        )

    n_muestra, _ = calcular_muestra(N)
    pct = round(n_muestra / N * 100, 1)

    with col_metrics:
        mc1, mc2 = st.columns(2)
        with mc1:
            st.markdown(f"""
            <div class="metric-green">
                <div class="icon-wrap">👥</div>
                <div>
                    <div class="metric-label">Muestra requerida</div>
                    <div class="metric-value">{n_muestra:,}</div>
                    <div class="metric-sub">🔼 {pct}% del total</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with mc2:
            st.markdown(f"""
            <div class="metric-green">
                <div class="icon-wrap">💼</div>
                <div>
                    <div class="metric-label">Total trabajadores</div>
                    <div class="metric-value">{N:,}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    if N <= 50:
        formula_txt = f"N ≤ 50 → Se encuesta al <strong>100% de la plantilla</strong>. Muestra = <strong>{n_muestra}</strong>"
    else:
        formula_txt = (
            f"Ecuación 1 — Guía III: &nbsp;"
            f"<code>n = (0.9604 × {N}) / (0.0025 × {N-1} + 0.9604) = {n_muestra} trabajadores</code>"
        )
    st.markdown(f'<div class="formula-box">ℹ️ &nbsp;{formula_txt}</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 2 — CARGA DE ARCHIVO
# ═══════════════════════════════════════════════════════════════════════════════
with st.container(border=True, key="card_paso2"):
    st.markdown('<span class="paso-pill">Paso 2 de 3</span>', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Sube las respuestas de los trabajadores</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-desc">Archivo Excel (.xlsx) con columnas P1 a P72 (escala 0–4). Columnas opcionales: ID, Area.</div>', unsafe_allow_html=True)

    col_up, col_panel = st.columns([1.6, 1], gap="large")

    with col_up:
        st.markdown("""
        <div style="text-align:center; color:#A7D68A; font-size:2.3rem; margin-bottom:0.2rem;">☁️</div>
        <div style="text-align:center; font-size:0.9rem; font-weight:600; color:#111827; margin-bottom:0.15rem;">
            Arrastra tu archivo aquí
        </div>
        <div style="text-align:center; font-size:0.8rem; color:#4B5563; margin-bottom:0.6rem;">
            o selecciona un archivo
        </div>
        """, unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Sube tu archivo Excel",
            type=["xlsx"],
            label_visibility="collapsed",
        )

    with col_panel:
        rng = np.random.default_rng(99)
        rows_t = []
        for i in range(1, 4):
            r = {"ID": f"EMP-{i:04d}", "Area": f"Área {i}"}
            for c in [f"P{j}" for j in range(1, 73)]:
                r[c] = int(rng.integers(0, 5))
            rows_t.append(r)
        df_t = pd.DataFrame(rows_t)
        buf_t = io.BytesIO()
        df_t.to_excel(buf_t, index=False)

        st.markdown("""
        <div class="req-panel">
            <div class="req-title">✅ Requisitos del archivo:</div>
            <ul>
                <li>Formato: .xlsx</li>
                <li>Columnas: P1 a P72</li>
                <li>Escala: 0–4</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div style="height:0.7rem"></div>', unsafe_allow_html=True)
        st.download_button(
            "⬇️  Plantilla Excel",
            data=buf_t.getvalue(),
            file_name="plantilla_nom035.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        st.markdown('<p style="text-align:center;font-size:0.75rem;color:#4B5563;margin-top:0.3rem">3 filas de ejemplo</p>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PASO 3 — RESULTADOS
# ═══════════════════════════════════════════════════════════════════════════════
if uploaded_file is not None:
    with st.container(border=True, key="card_paso3"):
        st.markdown('<span class="paso-pill">Paso 3 de 3</span>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Resultados del análisis</div>', unsafe_allow_html=True)

        try:
            df_raw = pd.read_excel(uploaded_file, engine="openpyxl")

            if df_raw.empty:
                st.error("El archivo está vacío.")
                st.stop()

            ok, faltantes, preguntas = validar_columnas(df_raw)

            if not ok:
                st.error("No se encontraron preguntas válidas en el archivo.")
                cols_reales = list(df_raw.columns[:10])
                st.markdown(f"""
                <div class="formula-box">
                ℹ️ Columnas detectadas: <code>{', '.join(str(c)[:40] for c in cols_reales)}</code>…<br>
                El archivo debe tener columnas <code>P1–P72</code> o venir de Google Forms con "Marca temporal" como primera columna.
                </div>
                """, unsafe_allow_html=True)
                st.stop()

            if len(faltantes) > 0:
                st.warning(
                    f"⚠️ Archivo parcial: se encontraron **{len(preguntas)} de 72** preguntas. "
                    f"Los puntajes se calcularán con las preguntas disponibles. "
                    f"Faltan: {', '.join(faltantes[:6])}{'...' if len(faltantes) > 6 else ''}"
                )

            with st.spinner("Calculando…"):
                df_res = procesar_dataframe(df_raw, preguntas)
            resumen = resumen_riesgo(df_res)

            total     = len(df_res)
            prom      = df_res["C_final"].mean()
            maximo    = df_res["C_final"].max()
            nivel_dom = resumen.loc[resumen["Conteo"].idxmax(), "Nivel_Riesgo"]

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Registros", f"{total:,}",
                      f"{'✓' if total >= n_muestra else '⚠'} muestra {'OK' if total >= n_muestra else 'insuficiente'}")
            m2.metric("C_final promedio", f"{prom:.1f}")
            m3.metric("C_final máximo", f"{maximo:.0f}")
            m4.metric("Nivel predominante", nivel_dom)

            if total < n_muestra:
                st.warning(
                    f"Tienes {total} registros, pero la muestra mínima es {n_muestra}. "
                    "Los resultados pueden no ser representativos."
                )

            st.markdown('<div style="height:0.5rem"></div>', unsafe_allow_html=True)

            tab1, tab2, tab3 = st.tabs(["Distribución de riesgo", "Puntajes individuales", "Tabla de datos"])

            with tab1:
                render_risk_summary(resumen)
            with tab2:
                render_charts(df_res)
            with tab3:
                render_table(df_res)

            st.markdown('<hr class="sep">', unsafe_allow_html=True)
            render_downloads(df_res, resumen)

        except Exception as e:
            st.error(f"Error al procesar el archivo: {e}")
            st.markdown("""
            <div class="formula-box">
            ⚠️ Verifica que el archivo sea un Excel válido (.xlsx), con columnas <code>P1–P72</code>,
            valores numéricos 0–4 y sin celdas combinadas en la fila de encabezados.
            </div>
            """, unsafe_allow_html=True)
