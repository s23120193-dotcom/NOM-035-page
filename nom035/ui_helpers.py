"""
ui_helpers.py — Componentes visuales minimalistas para NOM-035
==============================================================
"""

import io
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from config import CATEGORIAS_RIESGO, COLOR_RIESGO


# Paleta clara unificada con el tema blanco y verde
_BG        = "rgba(0,0,0,0)"
_GRID      = "#E5E7EB"
_TICK      = "#4B5563"
_FONT      = "#111827"
_FONT_MED  = "#374151"
_ACCENT    = "#3DA80E"


def _base_layout(height=320, **kwargs):
    """Layout Plotly claro minimalista reutilizable."""
    layout = dict(
        height=height,
        plot_bgcolor=_BG,
        paper_bgcolor=_BG,
        font=dict(family="Inter", color=_FONT_MED, size=11),
        margin=dict(t=16, b=16, l=8, r=8),
        xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(color=_TICK), title_font=dict(color=_TICK)),
        yaxis=dict(showgrid=True, gridcolor=_GRID, zeroline=False, tickfont=dict(color=_TICK), title_font=dict(color=_TICK)),
    )
    layout.update(kwargs)
    return layout


# ─────────────────────────────────────────────────────────────────────────────
# DISTRIBUCIÓN DE RIESGO
# ─────────────────────────────────────────────────────────────────────────────

def render_risk_summary(resumen: pd.DataFrame) -> None:
    """Gráfico de barras horizontales + lista de distribución."""

    if resumen.empty or resumen["Conteo"].sum() == 0:
        st.info("Sin datos suficientes para mostrar.")
        return

    # Filtrar niveles con al menos 1 registro para el gráfico de dona
    res_f = resumen[resumen["Conteo"] > 0]

    col_bar, col_dona = st.columns([3, 2], gap="large")

    # ── Barras horizontales ───────────────────────────────────────────────────
    with col_bar:
        fig = px.bar(
            resumen,
            y="Nivel_Riesgo",
            x="Conteo",
            orientation="h",
            color="Nivel_Riesgo",
            color_discrete_map=COLOR_RIESGO,
            text="Conteo",
        )
        fig.update_traces(
            textposition="outside",
            textfont=dict(color=_FONT_MED, size=12),
            marker_line_width=0,
        )
        # Orden de mayor a menor riesgo
        orden = [c["etiqueta"] for c in reversed(CATEGORIAS_RIESGO)]
        fig.update_yaxes(categoryorder="array", categoryarray=orden)
        fig.update_layout(
            **_base_layout(
                height=300,
                xaxis=dict(showgrid=True, gridcolor=_GRID, zeroline=False, tickfont=dict(color=_TICK)),
            ),
            showlegend=False,
            xaxis_title=None, yaxis_title=None,
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Dona ─────────────────────────────────────────────────────────────────
    with col_dona:
        fig2 = px.pie(
            res_f, names="Nivel_Riesgo", values="Conteo",
            color="Nivel_Riesgo", color_discrete_map=COLOR_RIESGO,
            hole=0.65,
        )
        fig2.update_traces(
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            marker_line=dict(width=2, color="#FFFFFF"),
            pull=[0.03] * len(res_f),
        )
        fig2.update_layout(
            **_base_layout(height=300, margin=dict(t=8, b=8, l=8, r=8)),
            showlegend=False,
        )
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ── Tabla de distribución ─────────────────────────────────────────────────
    st.markdown('<div style="height:0.25rem"></div>', unsafe_allow_html=True)
    for _, row in resumen.iterrows():
        if row["Conteo"] == 0:
            continue
        color = COLOR_RIESGO.get(row["Nivel_Riesgo"], "#555")
        pct   = row["Porcentaje"]
        bar_w = max(2, pct)
        st.markdown(f"""
<div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.55rem">
  <span style="width:9rem;font-size:0.8rem;color:#374151;font-weight:500;flex-shrink:0">{row['Nivel_Riesgo']}</span>
  <div style="flex:1;background:#E5E7EB;border-radius:999px;height:6px;overflow:hidden">
    <div style="width:{bar_w}%;background:{color};height:100%;border-radius:999px;transition:width .4s"></div>
  </div>
  <span style="width:3rem;text-align:right;font-size:0.8rem;color:#111827;font-weight:600;flex-shrink:0">{row['Conteo']}</span>
  <span style="width:3.5rem;text-align:right;font-size:0.75rem;color:#6B7280;flex-shrink:0">{pct:.1f}%</span>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# GRÁFICOS — PUNTAJES INDIVIDUALES
# ─────────────────────────────────────────────────────────────────────────────

def render_charts(df: pd.DataFrame) -> None:
    """Histograma de C_final y scatter de puntajes individuales."""

    col_h, col_s = st.columns(2, gap="large")

    # ── Histograma ────────────────────────────────────────────────────────────
    with col_h:
        st.markdown('<p style="font-size:0.75rem;color:#374151;margin-bottom:0.5rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase">Distribución C_final</p>', unsafe_allow_html=True)
        fig = px.histogram(
            df, x="C_final", nbins=25,
            color="Nivel_Riesgo", color_discrete_map=COLOR_RIESGO,
        )
        umbrales = [(50, "#2563EB"), (75, "#D97706"), (99, "#EA580C"), (140, "#DC2626")]
        for val, color in umbrales:
            fig.add_vline(x=val, line_dash="dot", line_color=color, line_width=1,
                          annotation_text=str(val),
                          annotation_font=dict(color=color, size=10),
                          annotation_position="top")
        fig.update_layout(**_base_layout(height=270), showlegend=False, xaxis_title=None, yaxis_title=None)
        fig.update_traces(marker_line_width=0, opacity=0.9)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Scatter ───────────────────────────────────────────────────────────────
    with col_s:
        st.markdown('<p style="font-size:0.75rem;color:#374151;margin-bottom:0.5rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase">Puntaje por trabajador</p>', unsafe_allow_html=True)
        df_p = df.reset_index(drop=True).copy()
        df_p["#"] = df_p.index + 1
        fig2 = px.scatter(
            df_p, x="#", y="C_final",
            color="Nivel_Riesgo", color_discrete_map=COLOR_RIESGO,
        )
        fig2.update_traces(marker=dict(size=6, opacity=0.75, line=dict(width=0)))
        fig2.update_layout(
            **_base_layout(height=270),
            showlegend=False,
            xaxis_title=None, yaxis_title=None,
        )
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ── Puntaje por dominio ───────────────────────────────────────────────────
    dom_cols = [c for c in df.columns if c.startswith("Dom_")]
    if dom_cols:
        st.markdown('<p style="font-size:0.75rem;color:#374151;margin:1rem 0 0.5rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase">Puntaje promedio por dominio</p>', unsafe_allow_html=True)
        promedios = df[dom_cols].mean().reset_index()
        promedios.columns = ["Dominio", "Puntaje"]
        promedios["Dominio"] = promedios["Dominio"].str.replace("Dom_", "", regex=False)

        fig3 = px.bar(
            promedios, x="Puntaje", y="Dominio", orientation="h",
            color="Puntaje",
            color_continuous_scale=["#059669", "#D97706", "#DC2626"],
            text=promedios["Puntaje"].round(1),
        )
        fig3.update_traces(textposition="outside", textfont=dict(color=_FONT_MED, size=11), marker_line_width=0)
        fig3.update_layout(
            **_base_layout(
                height=200,
                xaxis=dict(showgrid=True, gridcolor=_GRID, zeroline=False, tickfont=dict(color=_TICK)),
            ),
            coloraxis_showscale=False,
            showlegend=False,
            xaxis_title=None, yaxis_title=None,
        )
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})


# ─────────────────────────────────────────────────────────────────────────────
# TABLA DE DATOS
# ─────────────────────────────────────────────────────────────────────────────

def render_table(df: pd.DataFrame) -> None:
    """Tabla filtrable de resultados individuales."""
    niveles = df["Nivel_Riesgo"].unique().tolist()
    sel = st.multiselect(
        "Filtrar por nivel",
        options=niveles,
        default=niveles,
        label_visibility="collapsed",
    )
    df_f = df[df["Nivel_Riesgo"].isin(sel)] if sel else df

    # Columnas a mostrar: ocultar respuestas crudas P1–P72 y columna de color
    cols = [
        c for c in df_f.columns
        if not (c.startswith("P") and c[1:].isdigit()) and c != "Color_Riesgo"
    ]
    st.markdown(
        f'<p style="font-size:0.78rem;color:#4B5563;margin-bottom:0.5rem">'
        f'{len(df_f):,} de {len(df):,} registros</p>',
        unsafe_allow_html=True,
    )
    st.dataframe(df_f[cols], use_container_width=True, hide_index=True, height=380)


# ─────────────────────────────────────────────────────────────────────────────
# DESCARGAS
# ─────────────────────────────────────────────────────────────────────────────

def render_downloads(df: pd.DataFrame, resumen: pd.DataFrame) -> None:
    """Botones de descarga: CSV completo y Excel ejecutivo."""
    st.markdown(
        '<p style="font-size:0.75rem;color:#374151;margin-bottom:0.75rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase">Exportar resultados</p>',
        unsafe_allow_html=True,
    )
    col1, col2, _ = st.columns([1, 1, 2], gap="large")

    df_exp = df.drop(columns=["Color_Riesgo"], errors="ignore")

    # CSV completo
    with col1:
        csv = df_exp.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            "⬇ Resultados CSV",
            data=csv.encode("utf-8-sig"),
            file_name="nom035_resultados.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.markdown('<p style="font-size:0.72rem;color:#6B7280;margin-top:0.3rem">Todos los registros + puntajes</p>', unsafe_allow_html=True)

    # Excel ejecutivo (multi-hoja)
    with col2:
        buf = io.BytesIO()
        stats = df["C_final"].describe().round(2)
        stats_df = pd.DataFrame({"Estadístico": stats.index, "Valor": stats.values})
        res_exp = resumen[["Nivel_Riesgo", "Conteo", "Porcentaje"]].copy()
        res_exp["Porcentaje"] = res_exp["Porcentaje"].apply(lambda x: f"{x:.1f}%")

        with pd.ExcelWriter(buf, engine="openpyxl") as w:
            res_exp.to_excel(w, sheet_name="Distribución", index=False)
            stats_df.to_excel(w, sheet_name="Estadísticas", index=False)
            df_exp.to_excel(w, sheet_name="Datos completos", index=False)

        st.download_button(
            "⬇ Reporte Excel",
            data=buf.getvalue(),
            file_name="nom035_reporte.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        st.markdown('<p style="font-size:0.72rem;color:#6B7280;margin-top:0.3rem">3 hojas: distribución, stats, datos</p>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# (Mantener compatibilidad con funciones antiguas no usadas)
# ─────────────────────────────────────────────────────────────────────────────
def render_step_header(*args, **kwargs): pass
def mostrar_metricas_resumen(*args, **kwargs): pass
def mostrar_grafico_riesgo(*args, **kwargs): pass
def mostrar_grafico_dominios(*args, **kwargs): pass
def mostrar_tabla_resultados(*args, **kwargs): pass
def seccion_descarga(*args, **kwargs): pass
def badge_riesgo(nivel: str) -> str: return nivel
