"""
Movimiento de Inventario - DanuStore  ·  v3 (Panorama → Pronóstico a 3 meses → Detalle)
Elaborado por Nexxus Consulting · Equipo 6 · TI3002C

Cambios de la v3 (retroalimentación de los evaluadores):
  · Filtros en un menú lateral que siempre está visible y se puede ocultar.
  · Más contraste entre el fondo, los paneles y los textos.
  · Orden de lo general a lo particular: primero el panorama (descriptivo), después el pronóstico y al final el detalle.
  · Gráfica de doble eje: ventas (barras) e inventario en riesgo (línea).
  · Explicación de cada nivel de sobrestock en lenguaje sencillo.
  · Comparación "hoy" contra "en 3 meses si no se hace nada" (pronóstico de la red neuronal).
  · Las tablas de detalle pasan a su propia pestaña, con botón para descargar en CSV.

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
import html
import json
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

st.set_page_config(page_title="Movimiento de Inventario - DanuStore", layout="wide", initial_sidebar_state="expanded")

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
NAVY, TINTA = "#1F3A5F", "#1D2733"
GRIS = "#4B5563"            # texto secundario (contraste 7.6:1 sobre blanco)
GRIS_SUAVE = "#5F6B7A"      # texto terciario (contraste 5.4:1 sobre blanco)
FONDO, BORDE = "#E6EAF0", "#C3CCD6"
SOMBRA = "0 1px 3px rgba(16,24,40,.10), 0 1px 2px rgba(16,24,40,.06)"
NIVELES = ["Bajo", "Medio", "Alto", "Crítico"]
COL_NIVEL = ["#2E9E5B", "#D9A21B", "#E07A2E", "#C0392B"]
PILL = [("#DFF2E7", "#1E6B41"), ("#FDF1D6", "#6B4F00"), ("#FCE6D6", "#8A3F0C"), ("#FBE3E0", "#9A2A1F")]
SIGNIFICADO = ["El inventario se vende en pocos meses. Es el nivel sano.",
               "Rotación moderada. Conviene vigilarlo.",
               "El inventario tarda casi un año en venderse. Hay sobrestock.",
               "Más de un año para vender lo que hay. Dinero detenido que se debe liberar."]
ACCIONES = ["Reducir compras", "Transferir", "Reabastecer", "Mantener"]
COL_ACCION = ["#B03A2E", "#D9822B", "#2E9E5B", "#6B7785"]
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
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "box": '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5"/><path d="M12 13v8"/>',
    "shift": '<path d="M4 7h13l-3-3"/><path d="M20 17H7l3 3"/>',
}

# ──────────────────────────────────────────────────────────────────────────────
# Estilo global (CSS): fondo más oscuro que los paneles y menú lateral azul marino
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background: {FONDO}; }}
  .block-container {{ padding-top: 2.2rem; max-width: 1360px; }}
  html, body, [class*="css"] {{ font-family: 'Segoe UI', Inter, system-ui, sans-serif; }}
  [data-testid="stTabs"] [role="tablist"] {{ gap: 6px; margin-top: 14px; }}
  [data-testid="stTab"] {{ background: #FFFFFF; border: 1px solid {BORDE}; border-bottom: none;
      border-radius: 10px 10px 0 0; padding: 8px 18px !important; }}
  [data-testid="stTab"] p {{ font-size: 15px; font-weight: 700; color: {TINTA}; }}
  [data-testid="stTab"][aria-selected="true"] {{ background: {NAVY}; border-color: {NAVY}; }}
  [data-testid="stTab"][aria-selected="true"] p {{ color: #FFFFFF; }}
  .stPlotlyChart {{ background: #FFFFFF; border: 1px solid {BORDE}; border-radius: 12px; padding: 8px 6px 0; box-shadow: {SOMBRA}; }}
  [data-testid="stDataFrame"] {{ background: #FFFFFF; border: 1px solid {BORDE}; border-radius: 10px; padding: 4px; }}
  /* Menú lateral */
  [data-testid="stSidebar"] {{ background: {NAVY}; }}
  [data-testid="stSidebar"] * {{ color: #FFFFFF; }}
  [data-testid="stSidebar"] label p {{ font-size: 13px !important; font-weight: 700 !important; color: #FFFFFF !important; }}
  [data-testid="stSidebar"] [data-baseweb="select"] *, [data-testid="stSidebar"] [data-baseweb="input"] *,
  [data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-testid="stDateInputField"] * {{ color: {TINTA} !important; }}
  [data-testid="stSidebar"] summary {{ background: rgba(255,255,255,.12) !important; }}
  [data-testid="stSidebar"] summary * {{ color: #FFFFFF !important; font-weight: 700; }}
  [data-testid="stSidebar"] [data-testid="stExpander"] {{ background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.25); border-radius: 10px; }}
  [data-testid="stSidebar"] button[kind="secondary"] {{ background: #FFFFFF; border: none; }}
  [data-testid="stSidebar"] button[kind="secondary"] p {{ color: {NAVY} !important; font-weight: 700; }}
  [data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.25); }}
  [data-testid="stDownloadButton"] button {{ background: {NAVY}; border: none; }}
  [data-testid="stDownloadButton"] button * {{ color: #FFFFFF !important; font-weight: 700; }}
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
# Funciones de formato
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
    pad, fs = ("1px 7px", 11) if chico else ("2px 10px", 12)
    return f'<span style="display:inline-block;padding:{pad};border-radius:10px;font-size:{fs}px;font-weight:700;background:{bg};color:{fg};border:1px solid {fg}33;">{NIVELES[k]}</span>'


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


# ──────────────────────────────────────────────────────────────────────────────
# Componentes visuales
# ──────────────────────────────────────────────────────────────────────────────
PANEL = f"background:#FFFFFF;border:1px solid {BORDE};border-radius:12px;box-shadow:{SOMBRA};font-family:'Segoe UI',Inter,sans-serif;color:{TINTA};box-sizing:border-box;"


def encabezado_seccion(num: str, icono_: str, titulo: str, sub: str):
    st.html(f"""
    <div style="display:flex;align-items:center;gap:18px;padding:14px 20px;margin:22px 0 10px;{PANEL}border-left:6px solid {NAVY};">
      <span style="font-size:32px;font-weight:700;line-height:1;color:{NAVY};opacity:.35;">{num}</span>
      <span style="width:42px;height:42px;border-radius:10px;background:#E3ECF7;display:flex;align-items:center;justify-content:center;flex:none;">
        {icono(icono_)}</span>
      <div style="display:flex;flex-direction:column;gap:4px;">
        <span style="font-size:20px;font-weight:700;color:{NAVY};">{esc(titulo)}</span>
        <span style="font-size:13.5px;color:{GRIS};">{esc(sub)}</span>
      </div>
    </div>""")


def nota(texto_html: str, color: str = NAVY):
    """Recuadro de explicación para el usuario de negocio."""
    st.html(f'<div style="padding:12px 16px;margin:4px 0 10px;background:#F3F7FC;border:1px solid #BFD3EA;border-left:5px solid {color};'
            f'border-radius:10px;font-family:Segoe UI,Inter,sans-serif;font-size:13.5px;line-height:1.55;color:{TINTA};">{texto_html}</div>')


def tarjeta(titulo: str, sub: str, cuerpo: str, alto: int | None = None) -> str:
    h = f"min-height:{alto}px;" if alto else ""
    return f"""
    <div style="{h}padding:18px 20px;{PANEL}display:flex;flex-direction:column;gap:14px;">
      <div style="display:flex;flex-direction:column;gap:3px;">
        <span style="font-size:15px;font-weight:700;">{esc(titulo)}</span>
        <span style="font-size:12.5px;color:{GRIS};">{esc(sub)}</span>
      </div>{cuerpo}
    </div>"""


def tabla(columnas, filas, alto_max: int | None = None, fuente: int = 13) -> str:
    """columnas: [(titulo, 'l'|'r')]; filas: listas de celdas HTML ya formateadas."""
    th = f"padding:8px 10px;font-size:11.5px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:{GRIS};border-bottom:2px solid {BORDE};position:sticky;top:0;background:#F7F9FB;"
    td = "padding:8px 10px;border-bottom:1px solid #E6EAF0;font-variant-numeric:tabular-nums;white-space:nowrap;"
    cab = "".join(f'<th style="{th}text-align:{"right" if a == "r" else "left"};">{esc(c)}</th>' for c, a in columnas)
    cuerpo = "".join("<tr>" + "".join(
        f'<td style="{td}text-align:{"right" if a == "r" else "left"};">{celda}</td>' for celda, (_, a) in zip(fila, columnas)) + "</tr>"
                     for fila in filas)
    if not filas:
        cuerpo = f'<tr><td colspan="{len(columnas)}" style="{td}color:{GRIS};">Sin registros para los filtros seleccionados.</td></tr>'
    caja = f"max-height:{alto_max}px;overflow:auto;" if alto_max else "overflow-x:auto;"
    return f'<div style="{caja}"><table style="width:100%;border-collapse:collapse;font-size:{fuente}px;color:{TINTA};">' \
           f'<thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table></div>'


def kpi_html(titulo, valor, unidad, delta, bueno_si_sube, sufijo="%", vs="vs año anterior", ayuda="") -> str:
    if delta is None or not np.isfinite(delta):
        tendencia, color = f"— <span style='color:{GRIS_SUAVE};font-weight:400;'>sin año anterior</span>", GRIS_SUAVE
    else:
        bueno = (delta >= 0) == bueno_si_sube
        color = "#17693D" if bueno else "#A32D21"
        tendencia = f"{'▲' if delta >= 0 else '▼'} {delta:+.1f}{sufijo} <span style='color:{GRIS_SUAVE};font-weight:400;'>{vs}</span>"
    ayuda_html = f'<span style="font-size:11.5px;color:{GRIS_SUAVE};">{esc(ayuda)}</span>' if ayuda else ""
    return f"""<div style="min-height:128px;height:100%;padding:14px 16px;{PANEL}border-top:4px solid {NAVY};display:flex;flex-direction:column;justify-content:space-between;gap:4px;">
      <span style="font-size:12.5px;font-weight:700;color:{GRIS};">{esc(titulo)}</span>
      <span><span style="font-size:27px;font-weight:800;color:{NAVY};">{esc(valor)}</span> <span style="font-size:13px;color:{GRIS};">{esc(unidad)}</span></span>
      {ayuda_html}
      <span style="font-size:12.5px;font-weight:700;color:{color};">{tendencia}</span></div>"""


def grid(celdas, columnas: int, gap: int = 14) -> str:
    return f'<div style="display:grid;grid-template-columns:repeat({columnas},minmax(0,1fr));gap:{gap}px;">{"".join(celdas)}</div>'


def estilo_fig(fig, titulo, sub, alto=360, leyenda=True):
    fig.update_layout(height=alto, margin=dict(l=12, r=12, t=86, b=10), plot_bgcolor="white", paper_bgcolor="white",
                      title=dict(text=f"<b>{titulo}</b><br><span style='font-size:12.5px;color:{GRIS}'>{sub}</span>",
                                 x=0.01, y=0.96, font=dict(size=15.5, color=TINTA)),
                      font=dict(family="Segoe UI, Inter, sans-serif", size=12.5, color=TINTA), showlegend=leyenda,
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, font=dict(size=12), traceorder="normal"),
                      hoverlabel=dict(bgcolor="white", font_size=12.5))
    fig.update_yaxes(gridcolor="#E6EAF0", zeroline=False, tickfont=dict(color=GRIS))
    fig.update_xaxes(showgrid=False, tickfont=dict(color=GRIS))
    return fig


def descargar(df: pd.DataFrame, nombre: str, clave: str):
    st.download_button("⬇ Descargar CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name=nombre,
                       mime="text/csv", key=clave)


# ──────────────────────────────────────────────────────────────────────────────
# Carga de datos y modelo
# ──────────────────────────────────────────────────────────────────────────────
if not ARCHIVO.exists():
    st.error(f"No se encontró {ARCHIVO}. Vuelve a correr el paso 2 del notebook para localizar la data en Google Drive.")
    st.stop()

datos = cargar_datos(ARCHIVO)
with st.spinner("Preparando el modelo de pronóstico…"):
    dp, CORTES = entrenar_y_pronosticar(datos)
RANGOS = [f"hasta {CORTES[0]:.1f} meses", f"{CORTES[0]:.1f} a {CORTES[1]:.1f} meses",
          f"{CORTES[1]:.1f} a {CORTES[2]:.1f} meses", f"más de {CORTES[2]:.1f} meses"]


def orden_producto(nombre: str):
    sub, num = nombre.split(" · P")
    return sub, int(num)


def limpiar_filtros():
    for k in ("f_reg", "f_prod", "f_cat", "f_sub"):
        st.session_state[k] = "Todas" if k != "f_prod" else "Todos"
    st.session_state["f_fechas"] = (date(2024, 1, 1), date(2025, 12, 31))


# ──────────────────────────────────────────────────────────────────────────────
# Menú lateral: filtros y guía de niveles
# ──────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.html(f"""
    <div style="display:flex;align-items:center;gap:10px;padding:4px 0 10px;font-family:'Segoe UI',Inter,sans-serif;">
      {svg_img(LOGO_NEXXUS, 30, 30)}
      <div style="display:flex;flex-direction:column;line-height:1;"><span style="font-size:17px;font-weight:700;color:#FFFFFF;">nexxus</span>
        <span style="font-size:8px;font-weight:600;letter-spacing:.32em;color:#A9C4E4;margin-top:3px;">CONSULTING</span></div>
    </div>
    <div style="font-family:'Segoe UI',Inter,sans-serif;font-size:18px;font-weight:700;color:#FFFFFF;margin:6px 0 2px;">Filtros</div>
    <div style="font-family:'Segoe UI',Inter,sans-serif;font-size:12.5px;color:#D6E2F0;">Se aplican a todas las pestañas del tablero.</div>""")
    f_reg = st.selectbox("Región", ["Todas"] + sorted(dp["Región"].unique()), key="f_reg")
    f_cat = st.selectbox("Categoría", ["Todas"] + ORDEN_CATEGORIA, key="f_cat")
    base_sub = dp if f_cat == "Todas" else dp[dp["Categoría"] == f_cat]
    f_sub = st.selectbox("Subcategoría", ["Todas"] + sorted(base_sub["Subcategoría"].unique()), key="f_sub")
    base_prod = base_sub if f_sub == "Todas" else base_sub[base_sub["Subcategoría"] == f_sub]
    f_prod = st.selectbox("Producto", ["Todos"] + sorted(base_prod["Producto"].unique(), key=orden_producto), key="f_prod")
    fechas = st.date_input("Rango de fechas", value=(date(2024, 1, 1), date(2025, 12, 31)), min_value=date(2024, 1, 1),
                           max_value=date(2025, 12, 31), format="DD/MM/YYYY", key="f_fechas")
    st.button("Limpiar filtros", on_click=limpiar_filtros, width="stretch")
    st.divider()
    with st.expander("¿Qué significa cada nivel?", expanded=True):
        st.html("".join(
            f'<div style="display:flex;gap:10px;align-items:flex-start;margin:0 0 10px;font-family:Segoe UI,Inter,sans-serif;">'
            f'<span style="flex:none;margin-top:3px;">{punto(COL_NIVEL[k], 12)}</span>'
            f'<span style="font-size:12.5px;line-height:1.45;color:#FFFFFF;"><b>{NIVELES[k]}</b> ({RANGOS[k]} de inventario). '
            f'<span style="color:#D6E2F0;">{SIGNIFICADO[k]}</span></span></div>' for k in range(4)) +
            '<div style="font-size:11.5px;line-height:1.45;color:#D6E2F0;font-family:Segoe UI,Inter,sans-serif;">'
            'Los meses de inventario indican cuánto tardaría en venderse el stock al ritmo de venta actual.</div>')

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
rango = dims[dims["t"].between(T0, T1)]                  # flujos: se acumulan en el rango
cierre = dims[dims["t"] == T1].copy()                    # inventario: solo el último mes del rango


@st.cache_data
def destinos(_d: pd.DataFrame, t: int) -> dict:
    """Destino de transferencia: misma pieza en otra región con nivel Bajo pronosticado,
    priorizando la que no necesita reabastecer y luego la de menor cobertura."""
    m = _d[(_d["t"] == t) & (_d["nivel_pred"] == 0)].copy()
    m["prio"] = (m["accion"] != 2).astype(int)
    m = m.sort_values(["product_id", "prio", "Dias_Cobertura_Inventario"])
    return {pid: list(g["Región"]) for pid, g in m.groupby("product_id")}


def texto_accion(fila, dest_map) -> str:
    if fila["accion"] != 1:
        return ACCIONES[fila["accion"]]
    opciones = [r for r in dest_map.get(fila["product_id"], []) if r != fila["Región"]]
    return f"Transferir a {opciones[0]}" if opciones else "Liquidar (sin región destino)"


dest_map = destinos(dp, T1)
cierre["Acción"] = [texto_accion(f, dest_map) for _, f in cierre.iterrows()] if len(cierre) else []

# ──────────────────────────────────────────────────────────────────────────────
# Encabezado
# ──────────────────────────────────────────────────────────────────────────────
logo_danu = ""
if LOGO_DANU.exists():
    b64 = base64.b64encode(LOGO_DANU.read_bytes()).decode()
    logo_danu = f'<img src="data:image/png;base64,{b64}" alt="danu analítica" style="height:34px;">'
vista = " · ".join(x for x in [f_reg if f_reg != "Todas" else "Todas las regiones",
                               f_cat if f_cat != "Todas" else "Todas las categorías",
                               f_sub if f_sub != "Todas" else None, f_prod if f_prod != "Todos" else None] if x)
st.html(f"""
<div style="padding:16px 22px;border-radius:12px;background:{NAVY};color:#FFFFFF;display:flex;align-items:center;justify-content:space-between;gap:16px;font-family:'Segoe UI',Inter,sans-serif;box-shadow:{SOMBRA};">
  <div style="display:flex;flex-direction:column;gap:4px;">
    <span style="font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#A9C4E4;">Tablero de inventario</span>
    <span style="font-size:24px;font-weight:700;">Movimiento de Inventario - DanuStore</span>
    <span style="font-size:13px;color:#D6E2F0;">Vista: {esc(vista)} · {etiqueta_mes(T0)} a {etiqueta_mes(T1)}</span>
  </div>
  <div>{logo_danu}</div>
</div>""")

tab_pan, tab_pro, tab_det = st.tabs(["1 · Panorama general", "2 · Pronóstico a 3 meses", "3 · Detalle y descargas"])

# ──────────────────────────────────────────────────────────────────────────────
# Pestaña 1 · Panorama general (descriptivo)
# ──────────────────────────────────────────────────────────────────────────────
with tab_pan:
    if rango.empty or cierre.empty:
        st.warning("No hay datos para los filtros seleccionados.")
    else:
        cur_t = [t for t in MESES_OK if t >= 12]
        cur, prev = dims[dims["t"].isin(cur_t)], dims[dims["t"].isin([t - 12 for t in cur_t])]

        def var(a, b):
            return (a / b - 1) * 100 if cur_t and b else None

        cierre_prev = dims[dims["t"] == T1 - 12] if T1 >= 12 else dims.iloc[0:0]
        alto = lambda x: x.loc[x["nivel_obs"] >= 2, "valor_inv"].sum() / x["valor_inv"].sum() * 100 if x["valor_inv"].sum() else 0
        cumpl = lambda x: x["units_sold"].sum() / x["units_expected"].sum() if x["units_expected"].sum() else np.nan
        ventas, uds, esp = rango["sales_amount"].sum(), rango["units_sold"].sum(), rango["units_expected"].sum()
        inv = cierre["valor_inv"].sum()
        div_u, suf_u = (1e6, "M uds") if uds >= 1e6 else (1e3, "K uds") if uds >= 1e3 else (1, "uds")
        st.html('<div style="height:8px;"></div>' + grid([
            kpi_html("Ventas", dinero(ventas).replace(" M", "").replace(" K", ""), "M" if ventas >= 1e6 else "K",
                     var(cur["sales_amount"].sum(), prev["sales_amount"].sum()), True, ayuda="Monto vendido en el periodo"),
            kpi_html("Unidades vendidas", f"{uds / div_u:,.2f}" if div_u > 1 else f"{uds:,}", suf_u,
                     var(cur["units_sold"].sum(), prev["units_sold"].sum()), True, ayuda="Piezas vendidas en el periodo"),
            kpi_html("Cumplimiento de venta", f"{uds / esp * 100:.1f}", "%",
                     var(cumpl(cur), cumpl(prev)) if cur_t else None, True, ayuda="Vendido ÷ venta esperada"),
            kpi_html("Inventario al cierre", dinero(inv).replace(" M", "").replace(" K", ""), "M" if inv >= 1e6 else "K",
                     (inv / cierre_prev["valor_inv"].sum() - 1) * 100 if len(cierre_prev) and cierre_prev["valor_inv"].sum() else None, False,
                     ayuda=f"Valor del stock en {etiqueta_mes(T1)}"),
            kpi_html("Inventario en Alto y Crítico", f"{alto(cierre):.1f}", "% del valor",
                     alto(cierre) - alto(cierre_prev) if len(cierre_prev) else None, False, sufijo=" pp",
                     ayuda="Parte del inventario con sobrestock"),
        ], 5))

        # 01 · Ventas vs inventario en riesgo (doble eje)
        encabezado_seccion("01", "trend", "¿Cómo se comportan las ventas y el inventario?",
                           "Ventas de cada mes (barras) contra la parte del inventario con sobrestock Alto o Crítico (línea)")
        por_mes = rango.groupby("t").apply(lambda x: pd.Series({
            "ventas": x["sales_amount"].sum(),
            "alto": x.loc[x["nivel_obs"] >= 2, "valor_inv"].sum() / x["valor_inv"].sum() * 100 if x["valor_inv"].sum() else 0}),
            include_groups=False).reset_index()
        por_mes["Mes"] = por_mes["t"].map(etiqueta_mes)
        div_v, suf_v = (1e6, "M") if por_mes["ventas"].max() >= 1e6 else (1e3, "K")
        fig = go.Figure()
        fig.add_bar(x=por_mes["Mes"], y=por_mes["ventas"] / div_v, name=f"Ventas ($ {suf_v})", marker_color="#7FA8D6",
                    hovertemplate="%{x}<br>Ventas: $%{y:,.1f} " + suf_v + "<extra></extra>")
        fig.add_scatter(x=por_mes["Mes"], y=por_mes["alto"], name="Inventario en Alto y Crítico (%)", yaxis="y2",
                        mode="lines+markers", line=dict(color=COL_NIVEL[3], width=3), marker=dict(size=7),
                        hovertemplate="%{x}<br>Inventario en Alto y Crítico: %{y:.1f}%<extra></extra>")
        estilo_fig(fig, "Ventas mensuales e inventario en riesgo",
                   "Eje izquierdo: ventas del mes · Eje derecho: % del valor del inventario en niveles Alto y Crítico", alto=400)
        fig.update_layout(yaxis=dict(title=dict(text=f"Ventas ($ {suf_v})", font=dict(color="#3B6EA8")), tickfont=dict(color="#3B6EA8")),
                          yaxis2=dict(title=dict(text="Inventario en Alto y Crítico (%)", font=dict(color=COL_NIVEL[3])),
                                      overlaying="y", side="right", range=[0, 100], dtick=20, ticksuffix="%", showgrid=False,
                                      tickfont=dict(color=COL_NIVEL[3])),
                          bargap=0.35)
        st.plotly_chart(fig, width="stretch")
        pico = por_mes.loc[por_mes["ventas"].idxmax()]
        nota(f"En <b>{pico['Mes']}</b> se registró la venta más alta del periodo ({dinero(pico['ventas'])}). Cuando las ventas suben, "
             f"la línea roja baja: se vende más inventario y hay menos sobrestock. En promedio, el <b>{por_mes['alto'].mean():.0f}%</b> "
             f"del valor del inventario estuvo en niveles Alto o Crítico cada mes.", COL_NIVEL[3])

        # 02 · Salud del inventario por nivel
        encabezado_seccion("02", "layers", "¿Qué tan sano está el inventario?",
                           f"Composición del inventario al cierre de {etiqueta_mes(T1)} según los meses que tardaría en venderse")
        total_inv = cierre["valor_inv"].sum()
        tarjetas = []
        for k, n in enumerate(NIVELES):
            g = cierre[cierre["nivel_obs"] == k]
            tarjetas.append(f"""
            <div style="min-height:220px;height:100%;padding:16px 18px;{PANEL}border-top:6px solid {COL_NIVEL[k]};display:flex;flex-direction:column;justify-content:space-between;gap:8px;">
              <span style="display:flex;justify-content:space-between;align-items:center;">{pill(k)}<span style="font-size:12px;font-weight:700;color:{PILL[k][1]};">{RANGOS[k]}</span></span>
              <span style="font-size:12.5px;line-height:1.4;color:{GRIS};">{SIGNIFICADO[k]}</span>
              <span><span style="font-size:30px;font-weight:800;color:{NAVY};">{pct(g['valor_inv'].sum(), total_inv)}</span>
                <span style="font-size:12.5px;color:{GRIS};">del valor del inventario</span></span>
              <span style="display:flex;flex-direction:column;gap:3px;border-top:1px solid #E6EAF0;padding-top:8px;font-size:12.5px;color:{GRIS};">
                <span><b style="color:{TINTA};">{len(g):,}</b> producto–región · <b style="color:{TINTA};">{dinero(g['valor_inv'].sum())}</b></span>
                <span>Cumplimiento de venta: <b style="color:{TINTA};">{pct(g['units_sold'].sum(), g['units_expected'].sum())}</b></span></span>
            </div>""")
        st.html(grid(tarjetas, 4))

        # 03 · Regiones
        encabezado_seccion("03", "pin", "¿En qué regiones está el problema?",
                           "Valor del inventario por nivel de sobrestock y meses que tarda en venderse, por región")
        reg = cierre.pivot_table(index="Región", columns="nivel_obs", values="valor_inv", aggfunc="sum", fill_value=0).reindex(columns=range(4), fill_value=0)
        reg = reg.loc[(reg[2] + reg[3]).sort_values().index]
        izq, der = st.columns(2)
        fig = go.Figure()
        for k in range(4):
            fig.add_bar(y=reg.index, x=reg[k] / 1e6, orientation="h", name=NIVELES[k], marker_color=COL_NIVEL[k],
                        hovertemplate="%{y}<br>" + NIVELES[k] + ": $%{x:,.1f} M<extra></extra>")
        estilo_fig(fig, "Inventario por nivel de sobrestock", f"Valor del inventario al cierre ($ M) · ordenado por Alto + Crítico", alto=380)
        fig.update_layout(barmode="stack", xaxis=dict(title="$ millones", showgrid=True, gridcolor="#E6EAF0"))
        izq.plotly_chart(fig, width="stretch")
        cob = cierre.groupby("Región")["Dias_Cobertura_Inventario"].median().div(30.4).sort_values()
        niv_cob = pd.cut(cob, [-np.inf, *CORTES, np.inf], labels=False).astype(int)
        fig = go.Figure(go.Bar(y=cob.index, x=cob.values, orientation="h", marker_color=[COL_NIVEL[k] for k in niv_cob],
                               text=[f"{v:.1f} meses" for v in cob.values], textposition="outside",
                               hovertemplate="%{y}<br>%{x:.1f} meses de inventario<extra></extra>"))
        estilo_fig(fig, "Meses que tarda en venderse el inventario", "Cobertura mediana al cierre · el color indica el nivel de sobrestock", alto=380, leyenda=False)
        fig.update_layout(xaxis=dict(title="meses", showgrid=True, gridcolor="#E6EAF0", range=[0, cob.max() * 1.25 if len(cob) else 1]))
        der.plotly_chart(fig, width="stretch")

        # 04 · Productos
        encabezado_seccion("04", "box", "¿Qué productos concentran el sobrestock?",
                           "Ventas del periodo y reparto de los producto–región por nivel de sobrestock, por subcategoría")
        izq, der = st.columns(2)
        sub_v = rango.groupby("Subcategoría")["sales_amount"].sum().sort_values()
        fig = go.Figure(go.Bar(y=sub_v.index, x=sub_v.values / 1e6, orientation="h", marker_color="#3B6EA8",
                               text=[dinero(v) for v in sub_v.values], textposition="outside",
                               hovertemplate="%{y}<br>Ventas: $%{x:,.1f} M<extra></extra>"))
        estilo_fig(fig, "Ventas por subcategoría", "Monto vendido en el periodo ($ M)", alto=470, leyenda=False)
        fig.update_layout(xaxis=dict(title="$ millones", showgrid=True, gridcolor="#E6EAF0", range=[0, sub_v.max() / 1e6 * 1.25 if len(sub_v) else 1]))
        izq.plotly_chart(fig, width="stretch")
        sc = cierre.pivot_table(index="Subcategoría", columns="nivel_obs", values="product_id", aggfunc="count", fill_value=0).reindex(columns=range(4), fill_value=0)
        sc = sc.div(sc.sum(axis=1), axis=0) * 100
        sc = sc.loc[(sc[2] + sc[3]).sort_values().index]
        fig = go.Figure()
        for k in range(4):
            fig.add_bar(y=sc.index, x=sc[k], orientation="h", name=NIVELES[k], marker_color=COL_NIVEL[k],
                        hovertemplate="%{y}<br>" + NIVELES[k] + ": %{x:.0f}% de sus producto–región<extra></extra>")
        estilo_fig(fig, "Nivel de sobrestock por subcategoría", "% de los producto–región de cada subcategoría al cierre · ordenado por Alto + Crítico", alto=470)
        fig.update_layout(barmode="stack", xaxis=dict(title="% de producto–región", range=[0, 100], ticksuffix="%", showgrid=True, gridcolor="#E6EAF0"))
        der.plotly_chart(fig, width="stretch")

# ──────────────────────────────────────────────────────────────────────────────
# Pestaña 2 · Pronóstico a 3 meses (predictivo)
# ──────────────────────────────────────────────────────────────────────────────
with tab_pro:
    if cierre.empty:
        st.warning("No hay datos para los filtros seleccionados.")
    else:
        nota(f"<b>¿Cómo leer esta pestaña?</b> La red neuronal de la Etapa 5.1 pronostica en qué nivel de sobrestock estará cada producto–región "
             f"durante los <b>próximos 3 meses ({etiqueta_mes(T1 + 1)} a {etiqueta_mes(T1 + 3)}) si no se hace nada</b>. Se compara contra el nivel de "
             f"<b>hoy</b> ({etiqueta_mes(T1)}, el último mes del rango de fechas) para saber qué productos van a empeorar y actuar desde este mes. "
             "En datos que no vio al entrenar, el modelo acierta 8 de cada 10 casos.")

        # 01 · Hoy vs en 3 meses
        encabezado_seccion("01", "shift", "¿Cómo va a cambiar el inventario si no se hace nada?",
                           f"Nivel de hoy ({etiqueta_mes(T1)}) contra el nivel pronosticado para los próximos 3 meses, por producto–región")
        hoy, fut = cierre["nivel_obs"].astype(int), cierre["nivel_pred"].astype(int)
        grupos = [("Empeoran", fut > hoy, "#A32D21", "Suben de nivel de sobrestock"),
                  ("Se mantienen", fut == hoy, GRIS, "Siguen en el mismo nivel"),
                  ("Mejoran", fut < hoy, "#17693D", "Bajan de nivel de sobrestock")]
        a_crit = (fut == 3) & (hoy < 3)
        cards = [f"""<div style="min-height:112px;padding:14px 16px;{PANEL}border-top:4px solid {c};display:flex;flex-direction:column;justify-content:space-between;">
                   <span style="font-size:13px;font-weight:700;color:{c};">{t}</span>
                   <span><span style="font-size:28px;font-weight:800;color:{NAVY};">{int(m.sum()):,}</span> <span style="font-size:12.5px;color:{GRIS};">producto–región ({pct(m.sum(), len(m))})</span></span>
                   <span style="font-size:12.5px;color:{GRIS};">{s} · {dinero(cierre.loc[m, 'valor_inv'].sum())} de inventario</span></div>"""
                 for t, m, c, s in grupos]
        cards.append(f"""<div style="min-height:112px;padding:14px 16px;{PANEL}border-top:4px solid {COL_NIVEL[3]};background:#FDF3F1;display:flex;flex-direction:column;justify-content:space-between;">
                   <span style="font-size:13px;font-weight:700;color:#A32D21;">Pasan a Crítico</span>
                   <span><span style="font-size:28px;font-weight:800;color:#A32D21;">{int(a_crit.sum()):,}</span> <span style="font-size:12.5px;color:{GRIS};">producto–región</span></span>
                   <span style="font-size:12.5px;color:{GRIS};">Hoy no son críticos y lo serán en 3 meses · prioridad para actuar ya</span></div>""")
        st.html(grid(cards, 4))

        izq, der = st.columns([1.15, 1])
        mat = pd.crosstab(hoy, fut).reindex(index=range(4), columns=range(4), fill_value=0)
        mx = max(mat.values.max(), 1)
        celdas = [f'<div style="font-size:11.5px;font-weight:700;color:{GRIS};text-align:right;padding:6px;">Hoy ↓ · En 3 meses →</div>']
        celdas += [f'<div style="text-align:center;padding:6px;">{pill(c)}</div>' for c in range(4)]
        for r in range(4):
            celdas.append(f'<div style="display:flex;justify-content:flex-end;align-items:center;padding:6px;">{pill(r)}</div>')
            for c in range(4):
                v = int(mat.loc[r, c]); a = 0.12 + 0.6 * v / mx
                base = (163, 45, 33) if c > r else (23, 105, 61) if c < r else (75, 85, 99)
                celdas.append(f'<div style="text-align:center;padding:14px 4px;border-radius:8px;background:rgba({base[0]},{base[1]},{base[2]},{a:.2f});'
                              f'font-size:17px;font-weight:800;color:{TINTA if a < .5 else "#FFFFFF"};">{v:,}</div>')
        matriz = (f'<div style="display:grid;grid-template-columns:150px repeat(4,1fr);gap:6px;align-items:center;">{"".join(celdas)}</div>'
                  f'<div style="display:flex;gap:16px;margin-top:10px;font-size:12px;color:{GRIS};">'
                  f'<span>{punto("#A32D21", 10)} Empeoran</span><span>{punto("#4B5563", 10)} Se mantienen</span><span>{punto("#17693D", 10)} Mejoran</span></div>')
        izq.html(tarjeta("Cambio de nivel en 3 meses", "Número de producto–región: filas = nivel de hoy, columnas = nivel pronosticado", matriz, alto=380))
        cont = pd.DataFrame({"Hoy": hoy.value_counts().reindex(range(4), fill_value=0),
                             "En 3 meses (sin acciones)": fut.value_counts().reindex(range(4), fill_value=0)})
        fig = go.Figure()
        fig.add_bar(x=NIVELES, y=cont["Hoy"], name=f"Hoy ({etiqueta_mes(T1)})", marker_color="#9AA8B8",
                    text=cont["Hoy"], textposition="outside")
        fig.add_bar(x=NIVELES, y=cont["En 3 meses (sin acciones)"], name="En 3 meses, sin acciones", marker_color=COL_NIVEL,
                    text=cont["En 3 meses (sin acciones)"], textposition="outside")
        estilo_fig(fig, "Producto–región por nivel: hoy contra 3 meses", "Barras grises = hoy · barras de color = pronóstico sin acciones", alto=380)
        fig.update_layout(barmode="group", showlegend=False, yaxis=dict(range=[0, cont.values.max() * 1.2 if cont.values.max() else 1]))
        der.plotly_chart(fig, width="stretch")

        # 02 · Acciones recomendadas
        encabezado_seccion("02", "check", "¿Qué hacer desde este mes?",
                           "Acción recomendada para cada producto–región según su pronóstico a 3 meses y su demanda esperada")
        tarjetas = []
        for k, nombre in enumerate(ACCIONES):
            g = cierre[cierre["accion"] == k]
            top = ", ".join(g["Región"].value_counts().head(2).index) or "—"
            niveles = "".join(pill(l, chico=True) for l in NIVELES_ACCION[k])
            tarjetas.append(f"""
            <div style="min-height:218px;height:100%;padding:16px 18px;{PANEL}border-top:6px solid {COL_ACCION[k]};display:flex;flex-direction:column;justify-content:space-between;">
              <span style="display:flex;align-items:center;justify-content:space-between;gap:8px;"><span style="display:flex;align-items:center;gap:8px;font-size:15px;font-weight:700;">{punto(COL_ACCION[k], 11)}{nombre}</span><span style="display:flex;gap:4px;">{niveles}</span></span>
              <span><span style="font-size:30px;font-weight:800;color:{NAVY};">{len(g):,}</span> <span style="font-size:12.5px;color:{GRIS};">producto–región</span></span>
              <span style="font-size:12.5px;color:{GRIS};"><b style="color:{TINTA};">{dinero(g['valor_inv'].sum())}</b> valor del inventario</span>
              <span style="display:flex;flex-direction:column;gap:4px;border-top:1px solid #E6EAF0;padding-top:10px;font-size:12.5px;">
                <span>{QUE_HACER[k]}</span><span style="color:{GRIS};">Regiones principales: <b style="color:{TINTA};">{esc(top)}</b></span></span>
            </div>""")
        st.html(grid(tarjetas, 4))

        # 03 · Prioridades por región
        encabezado_seccion("03", "pin", "¿Dónde actuar primero?",
                           "Inventario por liberar (reducir compras o transferir) por región y transferencias recomendadas")
        izq, der = st.columns([1, 1.1])
        lib = cierre[cierre["accion"] <= 1].pivot_table(index="Región", columns="accion", values="valor_inv", aggfunc="sum", fill_value=0)
        lib = lib.reindex(index=REGIONES_OK, columns=[0, 1], fill_value=0)
        lib = lib.loc[lib.sum(axis=1).sort_values().index]
        fig = go.Figure()
        for k in (0, 1):
            fig.add_bar(y=lib.index, x=lib[k] / 1e6, orientation="h", name=ACCIONES[k], marker_color=COL_ACCION[k],
                        hovertemplate="%{y}<br>" + ACCIONES[k] + ": $%{x:,.1f} M<extra></extra>")
        estilo_fig(fig, "Inventario por liberar por región", "Valor del inventario con acción de reducir compras o transferir ($ M)", alto=400)
        fig.update_layout(barmode="stack", xaxis=dict(title="$ millones", showgrid=True, gridcolor="#E6EAF0"))
        izq.plotly_chart(fig, width="stretch")
        trans = cierre[cierre["accion"] == 1].sort_values("valor_inv", ascending=False)
        filas_t = []
        for _, f in trans.head(8).iterrows():
            destino = f["Acción"].replace("Transferir a ", "") if f["Acción"].startswith("Transferir a") else "Sin destino: liquidar"
            cob_dest = dp[(dp["t"] == T1) & (dp["product_id"] == f["product_id"]) & (dp["Región"] == destino)]["Dias_Cobertura_Inventario"]
            cobt = f"{f['meses_inv']:.1f} → {cob_dest.iloc[0] / 30.4:.1f}" if len(cob_dest) else f"{f['meses_inv']:.1f}"
            filas_t.append([f"<b>{esc(f['Producto'])}</b>", esc(f["Región"]), f'<b style="color:#17693D;">{esc(destino)}</b>', dinero(f["valor_inv"]), cobt])
        der.html(tarjeta("Principales transferencias recomendadas",
                         f"Producto–región en nivel Crítico con destino de mayor rotación · {len(trans)} casos (lista completa en la pestaña 3)",
                         tabla([("Producto", "l"), ("Origen", "l"), ("Destino", "l"), ("Inventario", "r"), ("Meses (origen → destino)", "r")], filas_t),
                         alto=400))

        # 04 · Consulta
        encabezado_seccion("04", "search", "Consulta de un producto",
                           "Nivel de hoy, pronóstico a 3 meses sin acciones y acción recomendada para un producto en una región")
        if not PRODUCTOS_OK:
            st.info("No hay productos para los filtros seleccionados.")
        else:
            a, b, c = st.columns(3)
            prod_def = "Botas · P113" if "Botas · P113" in PRODUCTOS_OK else PRODUCTOS_OK[0]
            q_prod = a.selectbox("Producto", PRODUCTOS_OK, index=PRODUCTOS_OK.index(prod_def), key="q_prod")
            regs_prod = sorted(dims[dims["Producto"] == q_prod]["Región"].unique())
            q_reg = b.selectbox("Región", regs_prod, index=regs_prod.index("Sureste") if "Sureste" in regs_prod else 0, key="q_reg")
            q_mes = c.selectbox("Mes de hoy", MESES_OK, index=len(MESES_OK) - 1, format_func=etiqueta_mes, key="q_mes")
            fila = dp[(dp["Producto"] == q_prod) & (dp["Región"] == q_reg) & (dp["t"] == q_mes)].iloc[0]
            k_hoy, k, acc = int(fila["nivel_obs"]), int(fila["nivel_pred"]), int(fila["accion"])
            texto = texto_accion(fila, destinos(dp, q_mes))
            cambio = "empeora" if k > k_hoy else "mejora" if k < k_hoy else "se mantiene"
            real = fila["nivel_real"]
            cuerpo = (f'<div style="display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:center;">'
                      f'<div style="padding:12px;border-radius:10px;background:#F3F5F8;border:1px solid {BORDE};text-align:center;">'
                      f'<div style="font-size:12px;font-weight:700;color:{GRIS};margin-bottom:6px;">HOY · {etiqueta_mes(q_mes)}</div>{pill(k_hoy)}'
                      f'<div style="font-size:12.5px;color:{GRIS};margin-top:6px;">{meses(fila["Dias_Cobertura_Inventario"])} de inventario</div></div>'
                      f'<span style="font-size:26px;color:{GRIS};">→</span>'
                      f'<div style="padding:12px;border-radius:10px;background:{PILL[k][0]};border:1px solid {PILL[k][1]}55;text-align:center;">'
                      f'<div style="font-size:12px;font-weight:700;color:{GRIS};margin-bottom:6px;">EN 3 MESES · SIN ACCIONES</div>{pill(k)}'
                      f'<div style="font-size:12.5px;color:{GRIS};margin-top:6px;">El nivel {cambio}</div></div></div>'
                      f'<div style="display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:10px;background:#F3F5F8;border-left:5px solid {COL_ACCION[acc]};">'
                      f'{punto(COL_ACCION[acc], 12)}<span style="display:flex;flex-direction:column;gap:2px;"><span style="font-size:16px;font-weight:700;">{esc(texto)}</span>'
                      f'<span style="font-size:12.5px;color:{GRIS};">{QUE_HACER[acc]} Demanda esperada {DEMANDA[int(fila["demanda"])].lower()}: {int(fila["units_expected"]):,} unidades al mes.</span></span></div>'
                      + (f'<span style="font-size:12px;color:{GRIS_SUAVE};">Nivel que realmente se observó en esos 3 meses: <b>{NIVELES[int(real)]}</b>.</span>' if pd.notna(real)
                         else f'<span style="font-size:12px;color:{GRIS_SUAVE};">Los 3 meses pronosticados todavía no tienen datos observados.</span>'))
            izq, der = st.columns(2)
            izq.html(tarjeta("Resultado del pronóstico", f"{q_prod} · {q_reg}", cuerpo, alto=330))
            probs = [fila[f"p_{n}"] for n in NIVELES]
            fig = go.Figure(go.Bar(x=NIVELES, y=[p * 100 for p in probs], marker_color=COL_NIVEL,
                                   marker_opacity=[1 if i == k else .35 for i in range(4)],
                                   text=[f"{p:.0%}" for p in probs], textposition="outside",
                                   hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
            estilo_fig(fig, "Probabilidad de cada nivel en 3 meses", "Qué tan seguro está el modelo de su pronóstico", alto=330, leyenda=False)
            fig.update_layout(yaxis=dict(range=[0, 115], ticksuffix="%"))
            der.plotly_chart(fig, width="stretch")

# ──────────────────────────────────────────────────────────────────────────────
# Pestaña 3 · Detalle y descargas
# ──────────────────────────────────────────────────────────────────────────────
with tab_det:
    if cierre.empty:
        st.warning("No hay datos para los filtros seleccionados.")
    else:
        nota("En esta pestaña está el detalle de cada producto–región, para revisar casos uno por uno. Las tablas se pueden ordenar "
             "dando clic en el encabezado de cada columna, buscar dentro de ellas y descargar en CSV para abrirlas en Excel.")
        base = cierre.assign(**{
            "Nivel hoy": cierre["nivel_obs"].map(dict(enumerate(NIVELES))),
            "Nivel en 3 meses (sin acciones)": cierre["nivel_pred"].map(dict(enumerate(NIVELES))),
            "Prob. del nivel pronosticado (%)": [round(f[f"p_{NIVELES[int(f['nivel_pred'])]}"] * 100, 1) for _, f in cierre.iterrows()],
            "Meses de inventario": cierre["meses_inv"].round(1),
            "Rotación (veces al año)": (12 / cierre["meses_inv"]).round(2),
            "Valor del inventario ($)": cierre["valor_inv"].round(0),
            "Cumplimiento de venta (%)": (cierre["units_sold"] / cierre["units_expected"] * 100).round(1),
        })
        cols = ["Producto", "Categoría", "Subcategoría", "Región", "Nivel hoy", "Nivel en 3 meses (sin acciones)",
                "Prob. del nivel pronosticado (%)", "Acción", "Valor del inventario ($)", "Meses de inventario",
                "Rotación (veces al año)", "Cumplimiento de venta (%)"]
        cfg = {"Valor del inventario ($)": st.column_config.NumberColumn(format="$%,.0f")}

        encabezado_seccion("01", "check", "Lista de prioridades",
                           "Producto–región con acción de reducir compras o transferir, ordenados por valor del inventario y por menor rotación")
        prio = base[base["accion"] <= 1].sort_values(["Valor del inventario ($)", "Meses de inventario"], ascending=[False, False])[cols]
        st.dataframe(prio, hide_index=True, width="stretch", height=380, column_config=cfg)
        descargar(prio, f"prioridades_{etiqueta_mes(T1).replace(' ', '_')}.csv", "d_prio")

        encabezado_seccion("02", "shift", "Transferencias recomendadas", "Origen, destino y cambio en los meses de inventario")
        tt = base[base["accion"] == 1].sort_values("Valor del inventario ($)", ascending=False).copy()
        tt["Destino"] = tt["Acción"].str.replace("Transferir a ", "", regex=False)
        cob_t = dp[dp["t"] == T1].set_index(["product_id", "Región"])["meses_inv"]
        tt["Meses de inventario en destino"] = [round(cob_t.get((p, r), np.nan), 1) for p, r in zip(tt["product_id"], tt["Destino"])]
        tt = tt.rename(columns={"Región": "Origen", "Meses de inventario": "Meses de inventario en origen"})
        cols_t = ["Producto", "Origen", "Destino", "Valor del inventario ($)", "Meses de inventario en origen", "Meses de inventario en destino"]
        st.dataframe(tt[cols_t], hide_index=True, width="stretch", height=320, column_config=cfg)
        descargar(tt[cols_t], f"transferencias_{etiqueta_mes(T1).replace(' ', '_')}.csv", "d_trans")

        encabezado_seccion("03", "layers", "Todos los producto–región",
                           f"Situación de hoy ({etiqueta_mes(T1)}) y pronóstico a 3 meses, ordenado por meses de inventario")
        todo = base.sort_values("Meses de inventario", ascending=False)[cols]
        st.dataframe(todo, hide_index=True, width="stretch", height=420, column_config=cfg)
        descargar(todo, f"producto_region_{etiqueta_mes(T1).replace(' ', '_')}.csv", "d_todo")

        encabezado_seccion("04", "pin", "Resumen por región y por subcategoría", "Ventas del periodo e inventario al cierre")
        izq, der = st.columns(2)
        with izq:
            rr = rango.groupby("Región").agg(**{"Ventas ($)": ("sales_amount", "sum"), "u": ("units_sold", "sum"), "e": ("units_expected", "sum")})
            rc = cierre.groupby("Región").agg(**{"Inventario al cierre ($)": ("valor_inv", "sum"), "Meses de inventario (mediana)": ("meses_inv", "median")})
            rr = rr.join(rc).assign(**{"Cumplimiento (%)": lambda x: (x["u"] / x["e"] * 100).round(1)}).drop(columns=["u", "e"])
            rr = rr.round({"Ventas ($)": 0, "Inventario al cierre ($)": 0, "Meses de inventario (mediana)": 1}).sort_values("Ventas ($)", ascending=False).reset_index()
            st.dataframe(rr, hide_index=True, width="stretch",
                         column_config={"Ventas ($)": st.column_config.NumberColumn(format="$%,.0f"),
                                        "Inventario al cierre ($)": st.column_config.NumberColumn(format="$%,.0f")})
            descargar(rr, "resumen_region.csv", "d_reg")
        with der:
            ss = rango.groupby(["Categoría", "Subcategoría"]).agg(**{"Ventas ($)": ("sales_amount", "sum"), "u": ("units_sold", "sum"), "e": ("units_expected", "sum")})
            sc2 = cierre.groupby("Subcategoría").agg(**{"Meses de inventario (mediana)": ("meses_inv", "median"),
                                                        "Producto–región en Alto o Crítico": ("nivel_obs", lambda s: int((s >= 2).sum()))})
            ss = ss.reset_index().merge(sc2.reset_index(), on="Subcategoría", how="left")
            ss["Cumplimiento (%)"] = (ss["u"] / ss["e"] * 100).round(1)
            ss = ss.drop(columns=["u", "e"]).round({"Ventas ($)": 0, "Meses de inventario (mediana)": 1}).sort_values("Ventas ($)", ascending=False)
            st.dataframe(ss, hide_index=True, width="stretch",
                         column_config={"Ventas ($)": st.column_config.NumberColumn(format="$%,.0f")})
            descargar(ss, "resumen_subcategoria.csv", "d_sub")

# ──────────────────────────────────────────────────────────────────────────────
# Pie de página
# ──────────────────────────────────────────────────────────────────────────────
st.html(f"""
<div style="margin-top:22px;padding:14px 18px;{PANEL}font-size:12px;color:{GRIS};line-height:1.7;">
  <div><b style="color:{TINTA};">Niveles de sobrestock</b> (meses que tardaría en venderse el inventario): Bajo hasta {CORTES[0]:.1f} · Medio {CORTES[0]:.1f} a {CORTES[1]:.1f} · Alto {CORTES[1]:.1f} a {CORTES[2]:.1f} · Crítico más de {CORTES[2]:.1f}. "Hoy" es el nivel observado en el último mes del rango; "en 3 meses" es el pronóstico de la red neuronal si no se toman acciones.</div>
  <div><b style="color:{TINTA};">Acciones:</b> Reducir compras = Alto, o Crítico con demanda esperada baja · Transferir = Crítico con demanda media o alta · Reabastecer = Bajo con demanda alta · Mantener = el resto.</div>
  <div><b style="color:{TINTA};">Cálculos:</b> ventas, unidades y cumplimiento se acumulan en el rango de fechas; el inventario (restante × precio de lista) se toma solo del último mes del rango, sin acumular meses.</div>
  <div><b style="color:{TINTA};">Fuente:</b> data_DanuStore_Equipo6_Mensual.csv. Pronóstico: red neuronal de la Etapa 5.1, que acierta 8 de cada 10 casos en datos que no vio al entrenar. Elaborado por Nexxus Consulting.</div>
</div>""")
