"""
Movimiento de Inventario - DanuStore  ·  v2 (Plan de acción + Diagnóstico)
Elaborado por Nexxus Consulting · Equipo 6 · TI3002C

Datos : data_DanuStore_Equipo6_Mensual.csv, leído directamente desde Google Drive
        (ruta guardada en rutas_drive.json; si no existe, se busca junto a app.py)
Logo  : logo_danu.png (opcional, misma lógica)
Modelo: Red neuronal MLP de la Etapa 5.1
        StandardScaler + MLP(64), alpha=0.001, learning_rate_init=0.001,
        partición 70/30 estratificada, random_state=42.
        Objetivo: nivel de sobrestock del trimestre siguiente (t+1…t+3) en 4 niveles por cuartiles.

Ejecutar:  streamlit run app.py
"""
import base64
import json
import html
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

st.set_page_config(page_title="Movimiento de Inventario - DanuStore", layout="wide")

CARPETA = Path(__file__).parent
# Rutas de Google Drive que guarda el paso 2 del notebook; si no existen, se usan archivos junto a app.py
RUTAS_DRIVE = CARPETA / "rutas_drive.json"
_rutas = json.loads(RUTAS_DRIVE.read_text(encoding="utf-8")) if RUTAS_DRIVE.exists() else {}
ARCHIVO = Path(_rutas.get("data") or CARPETA / "data_DanuStore_Equipo6_Mensual.csv")
LOGO_DANU = Path(_rutas.get("logo") or CARPETA / "logo_danu.png")
RANDOM_STATE = 42

# ──────────────────────────────────────────────────────────────────────────────
# Paleta y catálogos
# ──────────────────────────────────────────────────────────────────────────────
NAVY, GRIS, TINTA = "#1F3A5F", "#5B6673", "#1D2733"
NIVELES = ["Bajo", "Medio", "Alto", "Crítico"]
COL_NIVEL = ["#2E9E5B", "#E3B23C", "#E07A2E", "#C0392B"]
PILL = [("#DFF2E7", "#1E6B41"), ("#FDF1D6", "#7A5A00"), ("#FCE6D6", "#9A4A12"), ("#FBE3E0", "#A32D21")]
ACCIONES = ["Reducir compras", "Transferir", "Reabastecer", "Mantener"]
COL_ACCION = ["#B03A2E", "#D9822B", "#2E9E5B", "#8A96A3"]
NIVELES_ACCION = [[2, 3], [3], [0], [0, 1]]
QUE_HACER = ["Pausar o reducir el próximo pedido y activar promociones.",
             "Mover inventario a regiones de mayor rotación antes de comprar.",
             "Asegurar el próximo pedido para evitar faltantes.",
             "Conservar el nivel de compra actual y monitorear."]
DEMANDA = ["Baja", "Media", "Alta"]

MESES_EN = ["January", "February", "March", "April", "May", "June", "July",
            "August", "September", "October", "November", "December"]
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
REGION_ES = {"Zona Metropolitana de Guadalajara": "ZM Guadalajara", "Zona Metropolitana de Monterrey": "ZM Monterrey"}
CATEGORIA_ES = {"Accessories": "Accesorios", "Casual Wear": "Ropa casual", "Fitness Wear": "Ropa fitness", "Footwear": "Calzado"}
ORDEN_CATEGORIA = ["Calzado", "Accesorios", "Ropa casual", "Ropa fitness"]
SUBCAT_ES = {"Bags": "Bolsas", "Belts": "Cinturones", "Boots": "Botas", "Bottoms": "Bottoms", "Dresses": "Vestidos",
             "Hats": "Sombreros", "Jewelry": "Joyería", "Outerwear": "Chamarras", "Pants": "Pantalones",
             "Sandals": "Sandalias", "Shirts": "Camisas", "Sneakers": "Tenis", "Tops": "Tops"}

ICONOS = {
    "check": '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "alert": '<path d="M12 3.5l9 16H3z"/><path d="M12 10v4"/><path d="M12 17.2v.3"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "box": '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5"/><path d="M12 13v8"/>',
}

# ──────────────────────────────────────────────────────────────────────────────
# Estilo global (CSS)
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background: #F4F6F9; }}
  .block-container {{ padding-top: 3.4rem; max-width: 1320px; }}
  html, body, [class*="css"] {{ font-family: 'Segoe UI', Inter, system-ui, sans-serif; }}
  div[data-testid="stTabs"] button p {{ font-size: 15px; font-weight: 600; }}
  label p {{ font-size: 12px !important; font-weight: 600 !important; color: {GRIS} !important; }}
  div[data-testid="stVerticalBlockBorderWrapper"] {{ background: #FFFFFF; }}
  .stPlotlyChart {{ background: #FFFFFF; border: 1px solid #E3E7ED; border-radius: 12px; padding: 8px 6px 0; }}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Datos y modelo
# ──────────────────────────────────────────────────────────────────────────────
@st.cache_data
def cargar_datos(ruta: Path) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    df["mes"] = df["month"].map({m: i for i, m in enumerate(MESES_EN, 1)})
    df["t"] = (df["year"] - 2024) * 12 + df["mes"] - 1                      # 0..23
    df["Región"] = df["region"].replace(REGION_ES)
    df["Categoría"] = df["category"].map(CATEGORIA_ES)
    df["Subcategoría"] = df["subcategory"].map(SUBCAT_ES)
    df["Producto"] = df["Subcategoría"] + " · P" + df["product_id"].astype(str)
    df["meses_inv"] = df["Dias_Cobertura_Inventario"] / 30.4
    df["valor_inv"] = df["Stock_Restante_Mensual"] * df["static_price"]   # inventario × precio de lista (un solo mes)
    return df.sort_values(["region", "product_id", "t"]).reset_index(drop=True)


@st.cache_resource
def entrenar_y_pronosticar(df: pd.DataFrame):
    d = df.copy()
    cortes = d["meses_inv"].quantile([.25, .5, .75]).values
    g = d.groupby(["region", "product_id"])["meses_inv"]
    d["meses_trim"] = pd.concat([g.shift(-h) for h in (1, 2, 3)], axis=1).mean(axis=1, skipna=False)
    d["nivel_real"] = pd.cut(d["meses_trim"], [-np.inf, *cortes, np.inf], labels=False)
    d["nivel_obs"] = pd.cut(d["meses_inv"], [-np.inf, *cortes, np.inf], labels=False).astype(int)

    num, cat = ["units_expected", "percentage", "static_price", "mes"], ["region", "subcategory"]
    X_all = pd.get_dummies(d[num + cat], columns=cat, drop_first=True).astype(float)
    con_obj = d["nivel_real"].notna()
    X_tr, _, y_tr, _ = train_test_split(X_all[con_obj], d.loc[con_obj, "nivel_real"].astype(int),
                                        test_size=0.30, random_state=RANDOM_STATE,
                                        stratify=d.loc[con_obj, "nivel_real"].astype(int))
    modelo = Pipeline([("scaler", StandardScaler()),
                       ("mlp", MLPClassifier(hidden_layer_sizes=(64,), alpha=1e-3, learning_rate_init=1e-3,
                                             activation="relu", solver="adam", max_iter=500, early_stopping=True,
                                             validation_fraction=0.1, n_iter_no_change=10,
                                             random_state=RANDOM_STATE))]).fit(X_tr, y_tr)
    prob = modelo.predict_proba(X_all)
    d["nivel_pred"] = prob.argmax(1)
    for k, n in enumerate(NIVELES):
        d[f"p_{n}"] = prob[:, k]
    cortes_dem = d.loc[con_obj, "units_expected"].quantile([1 / 3, 2 / 3]).values
    d["demanda"] = pd.cut(d["units_expected"], [-np.inf, *cortes_dem, np.inf], labels=False).astype(int)
    lv, dm = d["nivel_pred"], d["demanda"]
    d["accion"] = np.select([((lv >= 2) & (dm == 0)) | ((lv == 2) & (dm >= 1)), (lv == 3) & (dm >= 1), (lv == 0) & (dm == 2)],
                            [0, 1, 2], default=3)
    return d, cortes


# ──────────────────────────────────────────────────────────────────────────────
# Componentes HTML
# ──────────────────────────────────────────────────────────────────────────────
def esc(x) -> str:
    return html.escape(str(x))


def dinero(v: float) -> str:
    return f"${v / 1e6:,.1f} M" if v >= 1e6 else f"${v / 1e3:,.0f} K" if v >= 1e3 else f"${v:,.0f}"


def meses(dias: float) -> str:
    return f"{dias / 30.4:.1f} meses"


def pct(a, b) -> str:
    return f"{a / b * 100:.1f}%" if b else "—"


def etiqueta_mes(t: int) -> str:
    return f"{MESES[t % 12]} {2024 + t // 12}"


def pill(k: int, chico=False) -> str:
    bg, fg = PILL[k]
    pad, fs = ("1px 7px", 10) if chico else ("2px 10px", 12)
    return f'<span style="display:inline-block;padding:{pad};border-radius:10px;font-size:{fs}px;font-weight:700;background:{bg};color:{fg};">{NIVELES[k]}</span>'


def svg_img(svg: str, w: int, h: int) -> str:
    """st.html no muestra <svg> en línea: se incrusta como imagen."""
    b64 = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{b64}" width="{w}" height="{h}" alt="" style="display:block;">'


def icono(nombre: str) -> str:
    return svg_img(f'<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{NAVY}" '
                   f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONOS[nombre]}</svg>', 22, 22)


LOGO_NEXXUS = ('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30" viewBox="0 0 30 30"><rect x="1" y="1" width="6" height="28" rx="1" fill="#FFFFFF"/>'
               '<rect x="23" y="1" width="6" height="28" rx="1" fill="#FFFFFF"/><polygon points="1,1 7,1 29,29 23,29" fill="#7FA8D6"/></svg>')


def punto(color: str, s: int = 9) -> str:
    return f'<span style="width:{s}px;height:{s}px;border-radius:50%;display:inline-block;flex:none;background:{color};"></span>'


def encabezado_seccion(num: str, icono_: str, titulo: str, sub: str):
    st.html(f"""
    <div style="display:flex;align-items:center;gap:20px;padding:16px 22px;margin:18px 0 10px;background:#FFFFFF;border:1px solid #E3E7ED;border-left:5px solid {NAVY};border-radius:12px;font-family:'Segoe UI',Inter,sans-serif;">
      <span style="font-size:36px;font-weight:300;line-height:1;color:#A9C4E4;">{num}</span>
      <span style="width:44px;height:44px;border-radius:10px;background:#EEF3F9;display:flex;align-items:center;justify-content:center;flex:none;">
        {icono(icono_)}</span>
      <div style="display:flex;flex-direction:column;gap:4px;">
        <span style="margin:0;font-size:20px;font-weight:700;color:{NAVY};">{esc(titulo)}</span>
        <span style="margin:0;font-size:13px;color:{GRIS};">{esc(sub)}</span>
      </div>
    </div>""")


def tarjeta(titulo: str, sub: str, cuerpo: str, alto: int | None = None) -> str:
    h = f"min-height:{alto}px;" if alto else ""
    return f"""
    <div style="{h}padding:18px 20px;background:#FFFFFF;border:1px solid #E3E7ED;border-radius:12px;display:flex;flex-direction:column;gap:14px;font-family:'Segoe UI',Inter,sans-serif;color:{TINTA};box-sizing:border-box;">
      <div style="display:flex;flex-direction:column;gap:3px;">
        <span style="font-size:15px;font-weight:700;">{esc(titulo)}</span>
        <span style="font-size:12px;color:{GRIS};">{esc(sub)}</span>
      </div>{cuerpo}
    </div>"""


def tabla(columnas, filas, alto_max: int | None = None, fuente: int = 12) -> str:
    """columnas: [(titulo, 'l'|'r')]; filas: listas de celdas HTML ya formateadas."""
    th = "padding:8px 10px;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#8A96A3;border-bottom:1px solid #E3E7ED;position:sticky;top:0;background:#FFFFFF;"
    td = "padding:8px 10px;border-bottom:1px solid #F0F2F5;font-variant-numeric:tabular-nums;white-space:nowrap;"
    cab = "".join(f'<th style="{th}text-align:{"right" if a == "r" else "left"};">{esc(c)}</th>' for c, a in columnas)
    cuerpo = "".join("<tr>" + "".join(
        f'<td style="{td}text-align:{"right" if a == "r" else "left"};">{celda}</td>' for celda, (_, a) in zip(fila, columnas)) + "</tr>"
                     for fila in filas)
    if not filas:
        cuerpo = f'<tr><td colspan="{len(columnas)}" style="{td}color:{GRIS};">Sin registros para los filtros seleccionados.</td></tr>'
    caja = f"max-height:{alto_max}px;overflow:auto;" if alto_max else "overflow-x:auto;"
    return f'<div style="{caja}"><table style="width:100%;border-collapse:collapse;font-size:{fuente}px;color:{TINTA};">' \
           f'<thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table></div>'


def barras_h(items, color: str = NAVY) -> str:
    """items: [(etiqueta, valor, texto)] → barras horizontales de una sola medida."""
    mx = max([v for _, v, _ in items] + [1e-9])
    return '<div style="display:flex;flex-direction:column;gap:13px;">' + "".join(
        f'<div style="display:grid;grid-template-columns:124px 1fr 76px;gap:12px;align-items:center;font-size:13px;">'
        f'<span style="color:#3D4752;">{esc(n)}</span><div style="height:12px;background:#F0F2F5;border-radius:6px;">'
        f'<div style="height:12px;border-radius:6px;background:{color};width:{v / mx * 100:.1f}%;"></div></div>'
        f'<span style="text-align:right;font-weight:700;">{esc(txt)}</span></div>' for n, v, txt in items) + "</div>"


def barras_nivel(valores, textos, alto: int = 200, resaltar: int | None = None) -> str:
    mx = max(list(valores) + [1e-9])
    cols = "".join(
        f'<div style="flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:6px;">'
        f'<span style="font-size:13px;font-weight:700;">{esc(t)}</span>'
        f'<div style="width:100%;max-width:88px;border-radius:6px 6px 0 0;background:{COL_NIVEL[k]};height:{max(1, v / mx * (alto - 30)):.0f}px;'
        f'opacity:{1 if resaltar is None or resaltar == k else .35};"></div></div>' for k, (v, t) in enumerate(zip(valores, textos)))
    ejes = "".join(f'<span style="flex:1;text-align:center;font-size:12px;font-weight:600;color:#3D4752;">{n}</span>' for n in NIVELES)
    return (f'<div style="height:{alto}px;display:flex;align-items:flex-end;gap:28px;padding:0 28px;border-bottom:1px solid #E3E7ED;">{cols}</div>'
            f'<div style="display:flex;gap:28px;padding:0 28px;">{ejes}</div>')


def kpi_html(titulo, valor, unidad, delta, bueno_si_sube, sufijo="%", vs="vs año anterior", color_titulo=None) -> str:
    if delta is None or not np.isfinite(delta):
        tendencia, color = "— <span style='color:#8A96A3;font-weight:400;'>sin año anterior</span>", "#8A96A3"
    else:
        bueno = (delta >= 0) == bueno_si_sube
        color = "#1E7A47" if bueno else "#B03A2E"
        tendencia = f"{'▲' if delta >= 0 else '▼'} {delta:+.1f}{sufijo} <span style='color:#8A96A3;font-weight:400;'>{vs}</span>"
    return f"""<div style="min-height:112px;height:100%;padding:14px 16px;background:#FFFFFF;border:1px solid #E3E7ED;border-radius:12px;display:flex;flex-direction:column;justify-content:space-between;box-sizing:border-box;font-family:'Segoe UI',Inter,sans-serif;">
      <span style="font-size:12px;font-weight:600;color:{GRIS};">{esc(titulo)}</span>
      <span><span style="font-size:26px;font-weight:700;color:{NAVY};">{esc(valor)}</span> <span style="font-size:13px;color:{GRIS};">{esc(unidad)}</span></span>
      <span style="font-size:12px;font-weight:600;color:{color};">{tendencia}</span></div>"""


def grid(celdas, columnas: int, gap: int = 14) -> str:
    return f'<div style="display:grid;grid-template-columns:repeat({columnas},minmax(0,1fr));gap:{gap}px;">{"".join(celdas)}</div>'


def grafica_linea(x, y, color, titulo, sub, formato):
    fig = go.Figure(go.Scatter(x=x, y=y, mode="lines+markers", line=dict(color=color, width=3), marker=dict(size=6),
                               hovertemplate="%{x}<br>%{y:" + formato + "}<extra></extra>"))
    fig.update_layout(height=300, margin=dict(l=12, r=12, t=64, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      title=dict(text=f"<b>{titulo}</b><br><span style='font-size:12px;color:{GRIS}'>{sub}</span>",
                                 x=0.01, y=0.95, font=dict(size=15, color=TINTA)),
                      font=dict(family="Segoe UI, Inter, sans-serif", size=12), showlegend=False)
    fig.update_yaxes(gridcolor="#F0F2F5", zeroline=False, tickfont=dict(color="#8A96A3"))
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#8A96A3"), tickangle=0, nticks=12)
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# Encabezado, filtros y carga
# ──────────────────────────────────────────────────────────────────────────────
if not ARCHIVO.exists():
    st.error(f"No se encontró {ARCHIVO}. Vuelve a correr el paso 2 del notebook para localizar la data en Google Drive.")
    st.stop()

logo_danu = ""
if LOGO_DANU.exists():
    b64 = base64.b64encode(LOGO_DANU.read_bytes()).decode()
    logo_danu = (f'<span style="width:1px;height:36px;background:rgba(255,255,255,.22);"></span>'
                 f'<img src="data:image/png;base64,{b64}" alt="danu analítica" style="height:34px;">')

st.html(f"""
<div style="padding:16px 22px;border-radius:12px;background:{NAVY};color:#FFFFFF;display:flex;align-items:center;justify-content:space-between;font-family:'Segoe UI',Inter,sans-serif;">
  <div style="display:flex;align-items:center;gap:18px;">
    <div style="display:flex;align-items:center;gap:10px;">
      {svg_img(LOGO_NEXXUS, 30, 30)}
      <div style="display:flex;flex-direction:column;line-height:1;"><span style="font-size:17px;font-weight:700;">nexxus</span>
        <span style="font-size:8px;font-weight:600;letter-spacing:.32em;color:#A9C4E4;margin-top:3px;">CONSULTING</span></div>
    </div>
    <span style="width:1px;height:36px;background:rgba(255,255,255,.22);"></span>
    <div style="display:flex;flex-direction:column;gap:3px;">
      <span style="font-size:10px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#A9C4E4;">Tablero de inventario</span>
      <span style="font-size:22px;font-weight:700;">Movimiento de Inventario - DanuStore</span>
    </div>
  </div>
  <div style="display:flex;align-items:center;gap:18px;">{logo_danu}</div>
</div>""")

datos = cargar_datos(ARCHIVO)
with st.spinner("Preparando el modelo de pronóstico…"):
    dp, CORTES = entrenar_y_pronosticar(datos)

REGIONES = sorted(dp["Región"].unique())


def orden_producto(nombre: str):
    sub, num = nombre.split(" · P")
    return sub, int(num)


def limpiar_filtros():
    for k in ("f_reg", "f_prod", "f_cat", "f_sub"):
        st.session_state[k] = "Todas" if k != "f_prod" else "Todos"
    st.session_state["f_fechas"] = (date(2024, 1, 1), date(2025, 12, 31))


with st.container(border=True):
    c1, c2, c3, c4, c5, c6 = st.columns([1, 1, 1, 1, 2, 0.55], vertical_alignment="bottom")
    f_reg = c1.selectbox("Región", ["Todas"] + REGIONES, key="f_reg")
    f_cat = c3.selectbox("Categoría", ["Todas"] + ORDEN_CATEGORIA, key="f_cat")
    base_sub = dp if f_cat == "Todas" else dp[dp["Categoría"] == f_cat]
    f_sub = c4.selectbox("Subcategoría", ["Todas"] + sorted(base_sub["Subcategoría"].unique()), key="f_sub")
    base_prod = base_sub if f_sub == "Todas" else base_sub[base_sub["Subcategoría"] == f_sub]
    f_prod = c2.selectbox("Producto", ["Todos"] + sorted(base_prod["Producto"].unique(), key=orden_producto), key="f_prod")
    fechas = c5.date_input("Rango de fechas", value=(date(2024, 1, 1), date(2025, 12, 31)), min_value=date(2024, 1, 1),
                           max_value=date(2025, 12, 31), format="DD/MM/YYYY", key="f_fechas")
    c6.button("Limpiar", on_click=limpiar_filtros, width="stretch")

ini, fin = fechas if isinstance(fechas, tuple) and len(fechas) == 2 else (date(2024, 1, 1), date(2025, 12, 31))
T0, T1 = (ini.year - 2024) * 12 + ini.month - 1, (fin.year - 2024) * 12 + fin.month - 1

mask = pd.Series(True, index=dp.index)
if f_reg != "Todas": mask &= dp["Región"] == f_reg
if f_cat != "Todas": mask &= dp["Categoría"] == f_cat
if f_sub != "Todas": mask &= dp["Subcategoría"] == f_sub
if f_prod != "Todos": mask &= dp["Producto"] == f_prod
dims = dp[mask]                                         # filtros de dimensión (sin fecha)
PRODUCTOS_OK = sorted(dims["Producto"].unique(), key=orden_producto)
REGIONES_OK = sorted(dims["Región"].unique())
MESES_OK = list(range(T0, T1 + 1))


@st.cache_data
def destinos(_d: pd.DataFrame, t: int) -> dict:
    """Destino de transferencia: misma pieza en otra región con nivel Bajo pronosticado,
    priorizando la que necesita reabastecer y luego la de menor cobertura."""
    m = _d[(_d["t"] == t) & (_d["nivel_pred"] == 0)].copy()
    m["prio"] = (m["accion"] != 2).astype(int)
    m = m.sort_values(["product_id", "prio", "Dias_Cobertura_Inventario"])
    return {pid: list(g["Región"]) for pid, g in m.groupby("product_id")}


def texto_accion(fila, dest_map) -> str:
    if fila["accion"] != 1:
        return ACCIONES[fila["accion"]]
    opciones = [r for r in dest_map.get(fila["product_id"], []) if r != fila["Región"]]
    return f"Transferir a {opciones[0]}" if opciones else "Liquidar (sin región destino)"


tab_plan, tab_diag = st.tabs(["Plan de acción", "Diagnóstico"])

# ──────────────────────────────────────────────────────────────────────────────
# Página 1 · Plan de acción (predictivo)
# ──────────────────────────────────────────────────────────────────────────────
with tab_plan:
    plan = dims[dims["t"] == T1].copy()                  # un renglón por producto–región del mes base
    dest_map = destinos(dp, T1)
    plan["Acción"] = [texto_accion(f, dest_map) for _, f in plan.iterrows()]

    encabezado_seccion("01", "check", "Acciones recomendadas",
                       "Acción sugerida por producto–región según el nivel de sobrestock pronosticado")
    tarjetas = []
    for k, nombre in enumerate(ACCIONES):
        g = plan[plan["accion"] == k]
        top = ", ".join(g["Región"].value_counts().head(2).index) or "—"
        niveles = "".join(pill(l, chico=True) for l in NIVELES_ACCION[k])
        tarjetas.append(f"""
        <div style="min-height:218px;height:100%;padding:16px 18px;background:#FFFFFF;border:1px solid #E3E7ED;border-top:4px solid {COL_ACCION[k]};border-radius:12px;display:flex;flex-direction:column;justify-content:space-between;box-sizing:border-box;font-family:'Segoe UI',Inter,sans-serif;color:{TINTA};">
          <span style="display:flex;align-items:center;justify-content:space-between;gap:8px;"><span style="display:flex;align-items:center;gap:8px;font-size:14px;font-weight:700;">{punto(COL_ACCION[k], 11)}{nombre}</span><span style="display:flex;gap:4px;">{niveles}</span></span>
          <span><span style="font-size:30px;font-weight:700;color:{NAVY};">{len(g):,}</span> <span style="font-size:12px;color:{GRIS};">producto–región</span></span>
          <span style="font-size:12px;color:{GRIS};"><b style="color:{TINTA};">{dinero(g['valor_inv'].sum())}</b> valor del inventario</span>
          <span style="display:flex;flex-direction:column;gap:4px;border-top:1px solid #EEF1F4;padding-top:10px;font-size:12px;">
            <span>{QUE_HACER[k]}</span><span style="color:{GRIS};">Regiones principales: <b style="color:{TINTA};">{esc(top)}</b></span></span>
        </div>""")
    st.html(grid(tarjetas, 4))

    with st.container(border=True):
        a, b = st.columns([3, 1], vertical_alignment="center")
        ver = a.segmented_control("Lista de prioridades", ["Prioridades"] + ACCIONES, default="Prioridades", key="plan_lista")
        todas = b.toggle("Ver todas", key="plan_todas")
        ver = ver or "Prioridades"
        if ver == "Prioridades":
            lista = plan[plan["accion"] <= 1].sort_values("valor_inv", ascending=False)
            sub = "Reducir compras y transferir, ordenada por valor del inventario"
        elif ver == "Reabastecer":
            lista = plan[plan["accion"] == 2].sort_values("Dias_Cobertura_Inventario")
            sub = "Ordenada de menor a mayor cobertura de inventario"
        else:
            lista = plan[plan["accion"] == ACCIONES.index(ver)].sort_values("valor_inv", ascending=False)
            sub = "Ordenada por valor del inventario"
        filas_vista = lista if todas else lista.head(12)
        filas = [[f'<span style="color:#8A96A3;">{i}</span>', f"<b>{esc(f['Producto'])}</b>", esc(f["Región"]), pill(int(f["nivel_pred"])),
                  f'<span style="display:inline-flex;align-items:center;gap:7px;font-weight:600;">{punto(COL_ACCION[f["accion"]])}{esc(f["Acción"])}</span>',
                  f"<b>{dinero(f['valor_inv'])}</b>", meses(f["Dias_Cobertura_Inventario"])]
                 for i, (_, f) in enumerate(filas_vista.iterrows(), 1)]
        st.html(f'<div style="font-family:Segoe UI,Inter,sans-serif;font-size:12px;color:{GRIS};margin-bottom:8px;">{sub} · {len(lista):,} producto–región</div>' +
                tabla([("#", "l"), ("Producto", "l"), ("Región", "l"), ("Sobrestock", "l"), ("Acción recomendada", "l"),
                       ("Valor del inventario", "r"), ("Cobertura", "r")], filas, alto_max=560 if todas else None, fuente=13))

    encabezado_seccion("02", "pin", "Distribución regional", "Inventario por liberar y transferencias recomendadas entre regiones")
    izq, der = st.columns(2)
    liberar = plan[plan["accion"] <= 1].groupby("Región")["valor_inv"].sum().reindex(REGIONES_OK, fill_value=0).sort_values(ascending=False)
    izq.html(tarjeta("Inventario por liberar por región", "Valor del inventario con acción de reducir compras o transferir",
                     barras_h([(r, v, dinero(v)) for r, v in liberar.items()]), alto=420))
    trans = plan[plan["accion"] == 1].sort_values("valor_inv", ascending=False)
    filas_t = []
    for _, f in trans.iterrows():
        destino = f["Acción"].replace("Transferir a ", "") if f["Acción"].startswith("Transferir a") else "Sin destino: liquidar"
        cob_dest = dp[(dp["t"] == T1) & (dp["product_id"] == f["product_id"]) & (dp["Región"] == destino)]["Dias_Cobertura_Inventario"]
        cob = f"{f['meses_inv']:.1f} → {cob_dest.iloc[0] / 30.4:.1f} meses" if len(cob_dest) else meses(f["Dias_Cobertura_Inventario"])
        filas_t.append([f"<b>{esc(f['Producto'])}</b>", esc(f["Región"]), f'<b style="color:#1E6B41;">{esc(destino)}</b>', dinero(f["valor_inv"]), cob])
    der.html(tarjeta("Transferencias recomendadas", f"Producto–región en nivel Crítico y región destino con mayor rotación · {len(trans)} casos",
                     tabla([("Producto", "l"), ("Origen", "l"), ("Destino", "l"), ("Inventario", "r"), ("Cobertura (origen → destino)", "r")],
                           filas_t, alto_max=300), alto=420))

    encabezado_seccion("03", "search", "Consulta de pronósticos", "Pronóstico del modelo por producto o por región para el mes base seleccionado")
    if not PRODUCTOS_OK:
        st.info("No hay productos para los filtros seleccionados.")
    else:
        st.markdown("##### Consulta por producto")
        a, b, c = st.columns(3)
        prod_def = "Botas · P113" if "Botas · P113" in PRODUCTOS_OK else PRODUCTOS_OK[0]
        q_prod = a.selectbox("Producto", PRODUCTOS_OK, index=PRODUCTOS_OK.index(prod_def), key="q_prod")
        q_reg = b.selectbox("Región", REGIONES_OK, index=REGIONES_OK.index("Sureste") if "Sureste" in REGIONES_OK else 0, key="q_reg")
        q_mes = c.selectbox("Mes base", MESES_OK, index=len(MESES_OK) - 1, format_func=etiqueta_mes, key="q_mes")
        fila = dp[(dp["Producto"] == q_prod) & (dp["Región"] == q_reg) & (dp["t"] == q_mes)].iloc[0]
        k, acc = int(fila["nivel_pred"]), int(fila["accion"])
        texto = texto_accion(fila, destinos(dp, q_mes))
        real = fila["nivel_real"]
        porque = [f"Cobertura del inventario en el mes base: {meses(fila['Dias_Cobertura_Inventario'])} al ritmo de venta vigente.",
                  f"Demanda esperada {DEMANDA[int(fila['demanda'])].lower()}: {int(fila['units_expected']):,} unidades mensuales.",
                  f"Nivel observado en el trimestre pronosticado: {NIVELES[int(real)]}." if pd.notna(real)
                  else "El trimestre pronosticado aún no tiene datos observados."]
        cuerpo = (f'<div style="display:flex;align-items:center;gap:12px;"><span style="font-size:13px;color:{GRIS};">Sobrestock pronosticado</span>{pill(k)}</div>'
                  f'<div style="display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:10px;background:#F4F6F9;border-left:4px solid {COL_ACCION[acc]};">'
                  f'{punto(COL_ACCION[acc], 12)}<span style="display:flex;flex-direction:column;gap:2px;"><span style="font-size:16px;font-weight:700;">{esc(texto)}</span>'
                  f'<span style="font-size:12px;color:#3D4752;">{QUE_HACER[acc]}</span></span></div>'
                  '<ul style="margin:0;padding-left:18px;font-size:13px;color:#3D4752;display:flex;flex-direction:column;gap:6px;">' +
                  "".join(f"<li>{esc(w)}</li>" for w in porque) + "</ul>")
        izq, der = st.columns(2)
        izq.html(tarjeta("Resultado del pronóstico", f"{q_prod} · {q_reg}", cuerpo, alto=320))
        probs = [fila[f"p_{n}"] for n in NIVELES]
        der.html(tarjeta("Probabilidad por nivel", "Distribución de probabilidad estimada por el modelo",
                         barras_nivel(probs, [f"{p:.0%}" for p in probs], alto=200, resaltar=k), alto=320))

        st.markdown("##### Consulta por región")
        a, b = st.columns(2)
        r_reg = a.selectbox("Región", REGIONES_OK, index=REGIONES_OK.index("Noroeste") if "Noroeste" in REGIONES_OK else 0, key="r_reg")
        r_mes = b.selectbox("Mes base", MESES_OK, index=len(MESES_OK) - 1, format_func=etiqueta_mes, key="r_mes")
        reg = dims[(dims["Región"] == r_reg) & (dims["t"] == r_mes)].sort_values(["nivel_pred", "Dias_Cobertura_Inventario"], ascending=False)
        dm = destinos(dp, r_mes)
        conteo = [int((reg["nivel_pred"] == i).sum()) for i in range(4)]
        izq, der = st.columns(2)
        izq.html(tarjeta("Productos por nivel de sobrestock", f"Número de productos por nivel pronosticado en {r_reg}",
                         barras_nivel(conteo, conteo, alto=250), alto=400))
        filas_r = [[f"<b>{esc(f['Producto'])}</b>", pill(int(f["nivel_pred"])),
                    f'<span style="display:inline-flex;align-items:center;gap:7px;">{punto(COL_ACCION[f["accion"]])}{esc(texto_accion(f, dm))}</span>']
                   for _, f in reg.iterrows()]
        der.html(tarjeta("Productos de la región", "Ordenados de mayor a menor nivel de sobrestock",
                         tabla([("Producto", "l"), ("Sobrestock", "l"), ("Acción recomendada", "l")], filas_r, alto_max=290), alto=400))

# ──────────────────────────────────────────────────────────────────────────────
# Página 2 · Diagnóstico (descriptivo)
# ──────────────────────────────────────────────────────────────────────────────
with tab_diag:
    rango = dims[dims["t"].between(T0, T1)]              # flujos: se acumulan en el rango
    cierre = dims[dims["t"] == T1]                       # inventario: solo el último mes del rango
    if rango.empty:
        st.warning("No hay datos para los filtros seleccionados.")
    else:
        cur_t = [t for t in MESES_OK if t >= 12]
        cur, prev = dims[dims["t"].isin(cur_t)], dims[dims["t"].isin([t - 12 for t in cur_t])]

        def var(a, b):
            return (a / b - 1) * 100 if cur_t and b else None

        cierre_prev = dims[dims["t"] == T1 - 12] if T1 >= 12 else dims.iloc[0:0]
        alto = lambda x: x.loc[x["nivel_obs"] >= 2, "valor_inv"].sum() / x["valor_inv"].sum() * 100 if x["valor_inv"].sum() else 0
        ventas, uds, esp = rango["sales_amount"].sum(), rango["units_sold"].sum(), rango["units_expected"].sum()
        cumpl = lambda x: x["units_sold"].sum() / x["units_expected"].sum() if x["units_expected"].sum() else np.nan
        inv = cierre["valor_inv"].sum()
        div_u, suf_u = (1e6, "M uds") if uds >= 1e6 else (1e3, "K uds") if uds >= 1e3 else (1, "uds")
        st.html(grid([
            kpi_html("Ventas", dinero(ventas).replace(" M", "").replace(" K", ""), "M" if ventas >= 1e6 else "K",
                     var(cur["sales_amount"].sum(), prev["sales_amount"].sum()), True),
            kpi_html("Unidades vendidas", f"{uds / div_u:,.2f}" if div_u > 1 else f"{uds:,}", suf_u,
                     var(cur["units_sold"].sum(), prev["units_sold"].sum()), True),
            kpi_html("Cumplimiento de venta", f"{uds / esp * 100:.1f}", "%",
                     var(cumpl(cur), cumpl(prev)) if cur_t else None, True),
            kpi_html("Valor del inventario al cierre", dinero(inv).replace(" M", "").replace(" K", ""), "M" if inv >= 1e6 else "K",
                     (inv / cierre_prev["valor_inv"].sum() - 1) * 100 if len(cierre_prev) and cierre_prev["valor_inv"].sum() else None, False),
            kpi_html("Inventario en Alto y Crítico", f"{alto(cierre):.1f}", "% del valor",
                     alto(cierre) - alto(cierre_prev) if len(cierre_prev) else None, False, sufijo=" pp"),
        ], 5))

        # 01 · Lista prioritaria
        encabezado_seccion("01", "alert", "Producto–región con mayor sobrestock", "Lista priorizada por cobertura del inventario al cierre del periodo")
        with st.container(border=True):
            todas_d = st.toggle("Ver todas", key="diag_todas")
            peor = cierre.sort_values("Dias_Cobertura_Inventario", ascending=False)
            peor_v = peor if todas_d else peor.head(12)
            ant = dp.set_index(["region", "product_id", "t"])["Dias_Cobertura_Inventario"]
            filas = []
            for i, (_, f) in enumerate(peor_v.iterrows(), 1):
                previo = ant.get((f["region"], f["product_id"], T1 - 1)) if T1 > 0 else None
                if previo is None:
                    var_txt = '<span style="color:#8A96A3;">—</span>'
                else:
                    dm_ = (f["Dias_Cobertura_Inventario"] - previo) / 30.4
                    var_txt = f'<span style="font-size:12px;font-weight:600;color:{"#B03A2E" if dm_ > 0 else "#1E7A47"};">{"▲ +" if dm_ >= 0 else "▼ "}{dm_:.1f} meses</span>'
                filas.append([f'<span style="color:#8A96A3;">{i}</span>', f"<b>{esc(f['Producto'])}</b>", esc(f["Región"]), pill(int(f["nivel_obs"])),
                              f"<b>{meses(f['Dias_Cobertura_Inventario'])}</b>", var_txt, dinero(f["valor_inv"]), pct(f["units_sold"], f["units_expected"])])
            st.html(f'<div style="font-family:Segoe UI,Inter,sans-serif;font-size:12px;color:{GRIS};margin-bottom:8px;">Ordenada de mayor a menor cobertura; la variación compara contra el mes anterior · {len(peor):,} producto–región</div>' +
                    tabla([("#", "l"), ("Producto", "l"), ("Región", "l"), ("Sobrestock", "l"), ("Cobertura", "r"), ("Variación", "r"),
                           ("Valor del inventario", "r"), ("Cumplimiento de venta", "r")], filas, alto_max=560 if todas_d else None, fuente=13))

        # 02 · Inventario por nivel
        encabezado_seccion("02", "layers", "Inventario por nivel de sobrestock",
                           "Composición del inventario al cierre del periodo según los meses que tardaría en venderse")
        rangos = [f"≤ {CORTES[0]:.1f} meses", f"{CORTES[0]:.1f}–{CORTES[1]:.1f} meses", f"{CORTES[1]:.1f}–{CORTES[2]:.1f} meses", f"> {CORTES[2]:.1f} meses"]
        total_inv = cierre["valor_inv"].sum()
        tarjetas = []
        for k, n in enumerate(NIVELES):
            g = cierre[cierre["nivel_obs"] == k]
            cob = meses(g["Dias_Cobertura_Inventario"].median()) if len(g) else "—"
            tarjetas.append(f"""
            <div style="min-height:196px;height:100%;padding:16px 18px;background:#FFFFFF;border:1px solid #E3E7ED;border-top:4px solid {COL_NIVEL[k]};border-radius:12px;display:flex;flex-direction:column;justify-content:space-between;box-sizing:border-box;font-family:'Segoe UI',Inter,sans-serif;color:{TINTA};">
              <span style="display:flex;justify-content:space-between;"><b style="font-size:14px;">Nivel {n}</b><span style="font-size:11px;font-weight:600;color:{PILL[k][1]};">{rangos[k]}</span></span>
              <span><span style="font-size:30px;font-weight:700;color:{NAVY};">{len(g):,}</span> <span style="font-size:12px;color:{GRIS};">producto–región</span></span>
              <span style="font-size:12px;color:{GRIS};"><b style="color:{TINTA};">{dinero(g['valor_inv'].sum())}</b> valor del inventario · <b style="color:{TINTA};">{pct(g['valor_inv'].sum(), total_inv)}</b> del total</span>
              <span style="display:flex;flex-direction:column;gap:4px;border-top:1px solid #EEF1F4;padding-top:10px;font-size:12px;color:{GRIS};">
                <span>Cobertura mediana: <b style="color:{TINTA};">{cob}</b></span><span>Cumplimiento de venta: <b style="color:{TINTA};">{pct(g['units_sold'].sum(), g['units_expected'].sum())}</b></span></span>
            </div>""")
        st.html(grid(tarjetas, 4))

        # 03 · Evolución mensual
        encabezado_seccion("03", "trend", "Evolución mensual",
                           "Comportamiento de las ventas y del inventario en niveles Alto y Crítico a lo largo del periodo")
        por_mes = rango.groupby("t").apply(lambda x: pd.Series({
            "ventas": x["sales_amount"].sum(),
            "alto": x.loc[x["nivel_obs"] >= 2, "valor_inv"].sum() / x["valor_inv"].sum() * 100 if x["valor_inv"].sum() else 0}),
            include_groups=False).reset_index()
        por_mes["Mes"] = por_mes["t"].map(etiqueta_mes)
        div_v, suf_v = (1e6, "M") if por_mes["ventas"].max() >= 1e6 else (1e3, "K")
        izq, der = st.columns(2)
        izq.plotly_chart(grafica_linea(por_mes["Mes"], por_mes["ventas"] / div_v, NAVY, f"Ventas por mes ($ {suf_v})", "Monto de venta mensual", ",.1f"),
                         width="stretch")
        der.plotly_chart(grafica_linea(por_mes["Mes"], por_mes["alto"], COL_NIVEL[2], "Inventario en niveles Alto y Crítico por mes (%)",
                                       "Participación en el valor total del inventario de cada mes", ".1f"), width="stretch")

        # 04 · Regiones
        encabezado_seccion("04", "pin", "Desempeño por región", "Ventas, cumplimiento e inventario de cada región con su nivel de sobrestock predominante")
        izq, der = st.columns(2)
        alto_reg = cierre[cierre["nivel_obs"] >= 2].groupby("Región")["valor_inv"].sum().reindex(sorted(cierre["Región"].unique()), fill_value=0)
        izq.html(tarjeta("Inventario en niveles Alto y Crítico por región", "Valor del inventario al cierre del periodo",
                         barras_h([(r, v, dinero(v)) for r, v in alto_reg.sort_values(ascending=False).items()]), alto=440))
        res = rango.groupby("Región").agg(v=("sales_amount", "sum"), u=("units_sold", "sum"), e=("units_expected", "sum")).sort_values("v", ascending=False)
        filas = []
        for r, x in res.iterrows():
            c = cierre[cierre["Región"] == r]
            pred = int(c["nivel_obs"].mode().iloc[0]) if len(c) else 0
            filas.append([f"<b>{esc(r)}</b>", dinero(x["v"]), pct(x["u"], x["e"]), dinero(c["valor_inv"].sum()),
                          meses(c["Dias_Cobertura_Inventario"].median()) if len(c) else "—", pill(pred)])
        der.html(tarjeta("Resumen por región", "Ordenado por ventas del periodo · nivel predominante al cierre",
                         tabla([("Región", "l"), ("Ventas", "r"), ("Cumpl.", "r"), ("Inventario", "r"), ("Cobertura", "r"), ("Nivel", "l")], filas), alto=440))

        # 05 · Productos
        encabezado_seccion("05", "box", "Desempeño por producto", "Ventas, cumplimiento y concentración de sobrestock por subcategoría")
        izq, der = st.columns(2)
        sub_v = rango.groupby("Subcategoría")["sales_amount"].sum().sort_values(ascending=False)
        izq.html(tarjeta("Ventas por subcategoría", "Monto de venta acumulado en el periodo",
                         barras_h([(s, v, dinero(v)) for s, v in sub_v.items()]), alto=560))
        filas = []
        for (cat, s), x in rango.groupby(["Categoría", "Subcategoría"]).agg(v=("sales_amount", "sum"), u=("units_sold", "sum"),
                                                                            e=("units_expected", "sum")).iterrows():
            c = cierre[cierre["Subcategoría"] == s]
            filas.append((ORDEN_CATEGORIA.index(cat), -x["v"], [f'<span style="color:{GRIS};">{esc(cat)}</span>', f"<b>{esc(s)}</b>", dinero(x["v"]),
                          pct(x["u"], x["e"]), meses(c["Dias_Cobertura_Inventario"].median()) if len(c) else "—",
                          f"<b>{int((c['nivel_obs'] >= 2).sum())} de {len(c)}</b>"]))
        filas = [f for *_, f in sorted(filas, key=lambda z: (z[0], z[1]))]
        der.html(tarjeta("Detalle por subcategoría", "Producto–región en niveles Alto y Crítico al cierre del periodo",
                         tabla([("Categoría", "l"), ("Subcategoría", "l"), ("Ventas", "r"), ("Cumpl.", "r"), ("Cobertura", "r"), ("Alto + Crít.", "r")],
                               filas, alto_max=460), alto=560))

# ──────────────────────────────────────────────────────────────────────────────
# Pie de página
# ──────────────────────────────────────────────────────────────────────────────
st.html(f"""
<div style="margin-top:18px;padding:14px 18px;background:#FFFFFF;border:1px solid #E3E7ED;border-radius:12px;font-family:'Segoe UI',Inter,sans-serif;font-size:11px;color:{GRIS};line-height:1.7;">
  <div><b style="color:{TINTA};">Niveles de sobrestock</b> (meses que tardaría en venderse el inventario): Bajo ≤ {CORTES[0]:.1f} · Medio {CORTES[0]:.1f}–{CORTES[1]:.1f} · Alto {CORTES[1]:.1f}–{CORTES[2]:.1f} · Crítico &gt; {CORTES[2]:.1f}. En el Plan de acción es el nivel pronosticado para el trimestre siguiente; en el Diagnóstico, el nivel observado.</div>
  <div><b style="color:{TINTA};">Acciones:</b> Reducir compras = Alto, o Crítico con demanda esperada baja · Transferir = Crítico con demanda media o alta · Reabastecer = Bajo con demanda alta · Mantener = el resto.</div>
  <div><b style="color:{TINTA};">Cálculos:</b> ventas, unidades y cumplimiento se acumulan en el rango de fechas; el inventario (restante × precio de lista) se toma solo del último mes del rango, sin acumular meses. El plan corresponde al trimestre siguiente al último mes del rango.</div>
  <div><b style="color:{TINTA};">Fuente:</b> data_DanuStore_Equipo6_Mensual.csv. Pronóstico: red neuronal de la Etapa 5.1, que acierta 8 de cada 10 casos en datos que no vio al entrenar. Elaborado por Nexxus Consulting.</div>
</div>""")
