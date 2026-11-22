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
NAVY, TINTA, ACENTO = "#1B314D", "#17212B", "#2B5C8A"
GRIS = "#4A5563"            # texto secundario (contraste 7.6:1 sobre blanco)
GRIS_SUAVE = "#5D6875"      # texto terciario (contraste 5.6:1 sobre blanco)
FONDO, BORDE, LINEA = "#E9ECF0", "#CDD4DC", "#E4E8ED"
SOMBRA = "0 1px 2px rgba(16,24,40,.08)"
FUENTE = "'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif"
FUENTE_TIT = "'Source Serif 4', Georgia, serif"
NIVELES = ["Bajo", "Medio", "Alto", "Crítico"]
COL_NIVEL = ["#2E9E5B", "#D9A21B", "#E07A2E", "#C0392B"]
PILL = [("#DFF2E7", "#1E6B41"), ("#FDF1D6", "#6B4F00"), ("#FCE6D6", "#8A3F0C"), ("#FBE3E0", "#9A2A1F")]
SIGNIFICADO = ["El inventario se vende en pocos meses. Es el nivel sano.",
               "Rotación moderada. Conviene vigilarlo.",
               "El inventario tarda casi un año en venderse. Hay sobrestock.",
               "Más de un año para vender lo que hay. Dinero detenido que se debe liberar."]
ACCIONES = ["Reducir compras", "Transferir", "Reabastecer", "Mantener"]
COL_ACCION = ["#B03A2E", "#D9822B", "#2E9E5B", "#6B7785"]
ACTIVA = ["Se activa con nivel Alto o Crítico", "Se activa con nivel Crítico", "Se activa con nivel Bajo", "Se activa con nivel Bajo o Medio"]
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
# Estilo global (CSS): fuentes, fondo más oscuro que los paneles y menú lateral oscuro
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap');
  [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background: {FONDO}; }}
  .block-container {{ padding-top: 3.2rem; max-width: 1360px; }}
  html, body, p, label, input, button, textarea, [class*="css"], [data-testid="stMarkdownContainer"] {{ font-family: {FUENTE}; }}
  [data-testid="stTabs"] [role="tablist"] {{ gap: 4px; margin-top: 18px; border-bottom: 1px solid {BORDE}; }}
  [data-testid="stTab"] {{ background: transparent; border: 1px solid transparent; border-bottom: none;
      border-radius: 6px 6px 0 0; padding: 8px 18px !important; }}
  [data-testid="stTab"] p {{ font-size: 14.5px; font-weight: 600; color: {GRIS}; }}
  [data-testid="stTab"]:hover p {{ color: {TINTA}; }}
  [data-testid="stTab"][aria-selected="true"] {{ background: #FFFFFF; border-color: {BORDE}; margin-bottom: -1px; }}
  [data-testid="stTab"][aria-selected="true"] p {{ color: {TINTA}; }}
  [data-baseweb="tab-highlight"] {{ background: {ACENTO} !important; }}
  .stPlotlyChart {{ background: #FFFFFF; border: 1px solid {BORDE}; border-radius: 8px; padding: 10px 8px 0; box-shadow: {SOMBRA}; }}
  [data-testid="stDataFrame"] {{ background: #FFFFFF; border: 1px solid {BORDE}; border-radius: 8px; padding: 4px; }}
  /* Menú lateral */
  [data-testid="stSidebar"] {{ background: {NAVY}; }}
  [data-testid="stSidebar"] * {{ color: #FFFFFF; }}
  [data-testid="stSidebar"] label p {{ font-size: 12px !important; font-weight: 600 !important; letter-spacing: .06em; text-transform: uppercase; color: #C9D6E6 !important; }}
  [data-testid="stSidebar"] [data-baseweb="select"] *, [data-testid="stSidebar"] [data-baseweb="input"] *,
  [data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-testid="stDateInputField"] * {{ color: {TINTA} !important; }}
  [data-testid="stSidebar"] [data-testid="stExpander"] {{ background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.22); border-radius: 8px; }}
  [data-testid="stSidebar"] summary {{ background: transparent !important; }}
  [data-testid="stSidebar"] summary * {{ color: #FFFFFF !important; font-weight: 600; }}
  [data-testid="stSidebar"] button[kind="secondary"] {{ background: transparent; border: 1px solid rgba(255,255,255,.55); border-radius: 6px; }}
  [data-testid="stSidebar"] button[kind="secondary"]:hover {{ background: rgba(255,255,255,.10); }}
  [data-testid="stSidebar"] button[kind="secondary"] p {{ color: #FFFFFF !important; font-weight: 600; }}
  [data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.22); }}
  [data-testid="stDownloadButton"] button {{ background: #FFFFFF; border: 1px solid {ACENTO}; border-radius: 6px; }}
  [data-testid="stDownloadButton"] button * {{ color: {ACENTO} !important; font-weight: 600; }}
  [data-testid="stDownloadButton"] button:hover {{ background: #EEF3F9; }}
  [data-testid="stWidgetLabel"] p {{ font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: {GRIS}; }}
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
    return f'<span style="display:inline-block;padding:{pad};border-radius:4px;font-size:{fs}px;font-weight:600;background:{bg};color:{fg};border:1px solid {fg}40;">{NIVELES[k]}</span>'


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
PANEL = f"background:#FFFFFF;border:1px solid {BORDE};border-radius:8px;box-shadow:{SOMBRA};font-family:{FUENTE};color:{TINTA};box-sizing:border-box;"
ETIQ = f"font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:{GRIS};"
CIFRA = f"font-size:30px;font-weight:600;color:{TINTA};font-variant-numeric:tabular-nums;letter-spacing:-.01em;line-height:1.1;"
TXT = f"font-size:13px;line-height:1.45;color:{GRIS};"


def encabezado_seccion(num: str, icono_: str, titulo: str, sub: str):
    st.html(f"""
    <div style="margin:36px 0 14px;padding-bottom:10px;border-bottom:1px solid {BORDE};font-family:{FUENTE};">
      <div style="font-size:11.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:{ACENTO};">Sección {num}</div>
      <div style="font-family:{FUENTE_TIT};font-size:24px;font-weight:600;color:{TINTA};margin-top:4px;line-height:1.25;">{esc(titulo)}</div>
      <div style="font-size:14px;color:{GRIS};margin-top:4px;">{esc(sub)}</div>
    </div>""")


def nota(texto_html: str, color: str = ACENTO):
    """Texto de lectura para el usuario de negocio, debajo de una gráfica o al inicio de una pestaña."""
    st.html(f'<div style="margin:10px 0 2px;padding:2px 0 2px 14px;border-left:3px solid {color};font-family:{FUENTE};'
            f'font-size:14px;line-height:1.6;color:{TINTA};max-width:1000px;">{texto_html}</div>')


def tarjeta(titulo: str, sub: str, cuerpo: str, alto: int | None = None) -> str:
    """alto: altura fija en px. Junto a una gráfica de Plotly con la misma altura, ambas quedan del mismo tamaño."""
    h = f"height:{alto}px;overflow:hidden;" if alto else ""
    return f"""
    <div style="{h}padding:18px 20px;{PANEL}display:flex;flex-direction:column;gap:14px;">
      <div style="display:flex;flex-direction:column;gap:3px;">
        <span style="font-size:15px;font-weight:600;color:{TINTA};">{esc(titulo)}</span>
        <span style="{TXT}">{esc(sub)}</span>
      </div>{cuerpo}
    </div>"""


def fila_tarjetas(tarjetas, gap: int = 14) -> str:
    """Fila de tarjetas alineadas. Cada tarjeta es una lista de renglones (HTML) y todas tienen los mismos renglones.
    Con CSS subgrid, cada renglón toma la misma altura en todas las tarjetas, así las cifras, los montos
    y los textos quedan a la misma altura aunque un título ocupe dos líneas."""
    n = len(tarjetas[0])
    cards = "".join(
        f'<div style="{PANEL}display:grid;grid-row:span {n};grid-template-rows:subgrid;row-gap:10px;padding:16px 18px;">'
        + "".join(f'<div style="min-width:0;align-self:start;">{r}</div>' for r in renglones) + "</div>"
        for renglones in tarjetas)
    return (f'<div style="display:grid;grid-template-columns:repeat({len(tarjetas)},minmax(0,1fr));'
            f'grid-template-rows:repeat({n},auto);column-gap:{gap}px;row-gap:0;">{cards}</div>')


def muestra(color: str, s: int = 10) -> str:
    """Cuadro de color que identifica un nivel o una acción."""
    return f'<span style="width:{s}px;height:{s}px;border-radius:2px;display:inline-block;flex:none;background:{color};"></span>'


def titulo_tarjeta(color: str, texto: str, derecha: str = "") -> str:
    return (f'<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">'
            f'<span style="display:flex;align-items:center;gap:8px;font-size:15px;font-weight:600;color:{TINTA};">{muestra(color)}{esc(texto)}</span>'
            f'<span style="font-size:12px;font-weight:600;color:{GRIS};white-space:nowrap;">{derecha}</span></div>')


def cifra(valor: str, unidad: str = "", color: str = TINTA) -> str:
    return (f'<span style="{CIFRA}color:{color};">{esc(valor)}</span>'
            + (f'<span style="font-size:13.5px;color:{GRIS};margin-left:6px;">{esc(unidad)}</span>' if unidad else ""))


def tabla(columnas, filas, alto_max: int | None = None, fuente: int = 13) -> str:
    """columnas: [(titulo, 'l'|'r')]; filas: listas de celdas HTML ya formateadas."""
    th = f"padding:8px 10px;font-size:11.5px;font-weight:600;letter-spacing:.05em;text-transform:uppercase;color:{GRIS};border-bottom:1px solid {BORDE};position:sticky;top:0;background:#FFFFFF;"
    td = f"padding:9px 10px;border-bottom:1px solid {LINEA};font-variant-numeric:tabular-nums;white-space:nowrap;"
    cab = "".join(f'<th style="{th}text-align:{"right" if a == "r" else "left"};">{esc(c)}</th>' for c, a in columnas)
    cuerpo = "".join("<tr>" + "".join(
        f'<td style="{td}text-align:{"right" if a == "r" else "left"};">{celda}</td>' for celda, (_, a) in zip(fila, columnas)) + "</tr>"
                     for fila in filas)
    if not filas:
        cuerpo = f'<tr><td colspan="{len(columnas)}" style="{td}color:{GRIS};">Sin registros para los filtros seleccionados.</td></tr>'
    caja = f"max-height:{alto_max}px;overflow:auto;" if alto_max else "overflow-x:auto;"
    return f'<div style="{caja}"><table style="width:100%;border-collapse:collapse;font-size:{fuente}px;color:{TINTA};font-family:{FUENTE};">' \
           f'<thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table></div>'


def kpi(titulo, valor, unidad, delta, bueno_si_sube, sufijo="%", vs="vs año anterior", ayuda="") -> list:
    if delta is None or not np.isfinite(delta):
        tendencia = f'<span style="font-size:13px;color:{GRIS_SUAVE};">Sin año anterior</span>'
    else:
        bueno = (delta >= 0) == bueno_si_sube
        color = "#17693D" if bueno else "#A32D21"
        tendencia = (f'<span style="font-size:13px;font-weight:600;color:{color};font-variant-numeric:tabular-nums;">'
                     f'{"▲" if delta >= 0 else "▼"} {delta:+.1f}{sufijo}</span> <span style="font-size:13px;color:{GRIS_SUAVE};">{vs}</span>')
    return [f'<span style="{ETIQ}">{esc(titulo)}</span>', cifra(valor, unidad), f'<span style="{TXT}">{esc(ayuda)}</span>',
            f'<div style="border-top:1px solid {LINEA};padding-top:8px;">{tendencia}</div>']


def grid(celdas, columnas: int, gap: int = 14) -> str:
    return f'<div style="display:grid;grid-template-columns:repeat({columnas},minmax(0,1fr));gap:{gap}px;">{"".join(celdas)}</div>'


def estilo_fig(fig, titulo, sub, alto=360, leyenda=True):
    fig.update_layout(height=alto, margin=dict(l=14, r=14, t=104, b=12), plot_bgcolor="white", paper_bgcolor="white",
                      title=dict(text=titulo, x=0.012, xanchor="left", y=0.965, yanchor="top",
                                 font=dict(family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif", size=15, color=TINTA, weight=600),
                                 subtitle=dict(text=sub, font=dict(family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif", size=13, color=GRIS))),
                      font=dict(family="IBM Plex Sans, Helvetica Neue, Arial, sans-serif", size=12.5, color=TINTA), showlegend=leyenda,
                      legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, font=dict(size=12.5), traceorder="normal"),
                      hoverlabel=dict(bgcolor="white", font_size=13, font_family="IBM Plex Sans, Arial, sans-serif"))
    fig.update_yaxes(gridcolor=LINEA, zeroline=False, tickfont=dict(color=GRIS))
    fig.update_xaxes(showgrid=False, tickfont=dict(color=GRIS))
    return fig


def descargar(df: pd.DataFrame, nombre: str, clave: str):
    st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name=nombre,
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
    <div style="display:flex;align-items:center;gap:10px;padding:4px 0 10px;font-family:{FUENTE};">
      {svg_img(LOGO_NEXXUS, 30, 30)}
      <div style="display:flex;flex-direction:column;line-height:1;"><span style="font-size:17px;font-weight:700;color:#FFFFFF;">nexxus</span>
        <span style="font-size:8px;font-weight:600;letter-spacing:.32em;color:#A9C4E4;margin-top:3px;">CONSULTING</span></div>
    </div>
    <div style="font-family:{FUENTE_TIT};font-size:20px;font-weight:600;color:#FFFFFF;margin:10px 0 2px;">Filtros</div>
    <div style="font-family:{FUENTE};font-size:12.5px;color:#D6E2F0;">Se aplican a todas las pestañas del tablero.</div>""")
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
            f'<div style="display:flex;gap:10px;align-items:flex-start;margin:0 0 10px;font-family:{FUENTE};">'
            f'<span style="flex:none;margin-top:4px;">{muestra(COL_NIVEL[k], 11)}</span>'
            f'<span style="font-size:12.5px;line-height:1.45;color:#FFFFFF;"><b>{NIVELES[k]}</b> ({RANGOS[k]} de inventario). '
            f'<span style="color:#D6E2F0;">{SIGNIFICADO[k]}</span></span></div>' for k in range(4)) +
            f'<div style="font-size:11.5px;line-height:1.45;color:#D6E2F0;font-family:{FUENTE};">'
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
<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:16px;padding:4px 0 14px;border-bottom:2px solid {TINTA};font-family:{FUENTE};">
  <div style="display:flex;flex-direction:column;gap:6px;">
    <span style="font-size:11.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:{ACENTO};">Nexxus Consulting · Tablero de inventario</span>
    <span style="font-family:{FUENTE_TIT};font-size:32px;font-weight:600;color:{TINTA};line-height:1.15;">Movimiento de Inventario - DanuStore</span>
    <span style="font-size:14px;color:{GRIS};">{esc(vista)} · {etiqueta_mes(T0)} a {etiqueta_mes(T1)}</span>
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
        st.html('<div style="height:10px;"></div>' + fila_tarjetas([
            kpi("Ventas", dinero(ventas).replace(" M", "").replace(" K", ""), "M" if ventas >= 1e6 else "K",
                     var(cur["sales_amount"].sum(), prev["sales_amount"].sum()), True, ayuda="Monto vendido en el periodo"),
            kpi("Unidades vendidas", f"{uds / div_u:,.2f}" if div_u > 1 else f"{uds:,}", suf_u,
                     var(cur["units_sold"].sum(), prev["units_sold"].sum()), True, ayuda="Piezas vendidas en el periodo"),
            kpi("Cumplimiento de venta", f"{uds / esp * 100:.1f}", "%",
                     var(cumpl(cur), cumpl(prev)) if cur_t else None, True, ayuda="Vendido ÷ venta esperada"),
            kpi("Inventario al cierre", dinero(inv).replace(" M", "").replace(" K", ""), "M" if inv >= 1e6 else "K",
                     (inv / cierre_prev["valor_inv"].sum() - 1) * 100 if len(cierre_prev) and cierre_prev["valor_inv"].sum() else None, False,
                     ayuda=f"Valor del stock en {etiqueta_mes(T1)}"),
            kpi("Inventario en Alto y Crítico", f"{alto(cierre):.1f}", "% del valor",
                     alto(cierre) - alto(cierre_prev) if len(cierre_prev) else None, False, sufijo=" pp",
                     ayuda="Parte del inventario con sobrestock"),
        ]))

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
            tarjetas.append([
                titulo_tarjeta(COL_NIVEL[k], n, RANGOS[k]),
                f'<span style="{TXT}">{SIGNIFICADO[k]}</span>',
                cifra(pct(g["valor_inv"].sum(), total_inv), "del valor del inventario"),
                f'<div style="border-top:1px solid {LINEA};padding-top:8px;display:flex;justify-content:space-between;font-size:13px;color:{GRIS};">'
                f'<span>{len(g):,} producto–región</span><b style="color:{TINTA};font-variant-numeric:tabular-nums;">{dinero(g["valor_inv"].sum())}</b></div>',
                f'<div style="display:flex;justify-content:space-between;font-size:13px;color:{GRIS};">'
                f'<span>Cumplimiento de venta</span><b style="color:{TINTA};font-variant-numeric:tabular-nums;">{pct(g["units_sold"].sum(), g["units_expected"].sum())}</b></div>',
            ])
        st.html(fila_tarjetas(tarjetas))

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
        estilo_fig(fig, "Inventario por nivel de sobrestock", "Valor del inventario al cierre ($ M)", alto=380)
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
        estilo_fig(fig, "Nivel de sobrestock por subcategoría", "% de los producto–región de cada subcategoría al cierre", alto=470)
        fig.update_layout(barmode="stack", xaxis=dict(title="% de producto–región", range=[0, 100], ticksuffix="%", showgrid=True, gridcolor="#E6EAF0"))
        der.plotly_chart(fig, width="stretch")

# ──────────────────────────────────────────────────────────────────────────────
# Pestaña 2 · Pronóstico a 3 meses (predictivo)
# ──────────────────────────────────────────────────────────────────────────────
with tab_pro:
    if cierre.empty:
        st.warning("No hay datos para los filtros seleccionados.")
    else:
        # 01 · Hoy vs en 3 meses
        encabezado_seccion("01", "shift", "¿Cómo va a cambiar el inventario si no se hace nada?",
                           f"Nivel de hoy ({etiqueta_mes(T1)}) contra el nivel pronosticado para los próximos 3 meses, por producto–región")
        hoy, fut = cierre["nivel_obs"].astype(int), cierre["nivel_pred"].astype(int)
        grupos = [("Empeoran", fut > hoy, "#A32D21", "Suben de nivel de sobrestock"),
                  ("Se mantienen", fut == hoy, GRIS, "Siguen en el mismo nivel"),
                  ("Mejoran", fut < hoy, "#17693D", "Bajan de nivel de sobrestock")]
        a_crit = (fut == 3) & (hoy < 3)
        cards = [[f'<span style="font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:{c};">{t}</span>',
                  cifra(f"{int(m.sum()):,}", f"producto–región · {pct(m.sum(), len(m))}"),
                  f'<span style="{TXT}">{s} · {dinero(cierre.loc[m, "valor_inv"].sum())} de inventario</span>']
                 for t, m, c, s in grupos]
        cards.append([f'<span style="font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#A32D21;">Pasan a Crítico</span>',
                      cifra(f"{int(a_crit.sum()):,}", "producto–región", "#A32D21"),
                      f'<span style="{TXT}">Hoy no son críticos y lo serán en 3 meses. Son la prioridad para actuar ya.</span>'])
        st.html('<div style="height:4px;"></div>' + fila_tarjetas(cards))
        st.html('<div style="height:14px;"></div>')

        izq, der = st.columns([1.15, 1])
        mat = pd.crosstab(hoy, fut).reindex(index=range(4), columns=range(4), fill_value=0)
        mx = max(mat.values.max(), 1)
        celdas = [f'<div style="{ETIQ}font-size:11px;text-align:right;padding:6px;">Hoy ↓ · En 3 meses →</div>']
        celdas += [f'<div style="text-align:center;padding:6px;">{pill(c)}</div>' for c in range(4)]
        for r in range(4):
            celdas.append(f'<div style="display:flex;justify-content:flex-end;align-items:center;padding:6px;">{pill(r)}</div>')
            for c in range(4):
                v = int(mat.loc[r, c]); a = 0.12 + 0.6 * v / mx
                base = (163, 45, 33) if c > r else (23, 105, 61) if c < r else (75, 85, 99)
                celdas.append(f'<div style="text-align:center;padding:14px 4px;border-radius:4px;background:rgba({base[0]},{base[1]},{base[2]},{a:.2f});'
                              f'font-size:17px;font-weight:600;font-variant-numeric:tabular-nums;color:{TINTA if a < .5 else "#FFFFFF"};">{v:,}</div>')
        matriz = (f'<div style="display:grid;grid-template-columns:150px repeat(4,1fr);gap:6px;align-items:center;">{"".join(celdas)}</div>'
                  f'<div style="display:flex;gap:16px;margin-top:10px;font-size:12px;color:{GRIS};">'
                  f'<span style="display:flex;align-items:center;gap:6px;">{muestra("#A32D21")} Empeoran</span><span style="display:flex;align-items:center;gap:6px;">{muestra("#4B5563")} Se mantienen</span><span style="display:flex;align-items:center;gap:6px;">{muestra("#17693D")} Mejoran</span></div>')
        izq.html(tarjeta("Cambio de nivel en 3 meses", "Número de producto–región: filas = nivel de hoy, columnas = nivel pronosticado", matriz, alto=440))
        cont = pd.DataFrame({"Hoy": hoy.value_counts().reindex(range(4), fill_value=0),
                             "En 3 meses (sin acciones)": fut.value_counts().reindex(range(4), fill_value=0)})
        fig = go.Figure()
        fig.add_bar(x=NIVELES, y=cont["Hoy"], name=f"Hoy ({etiqueta_mes(T1)})", marker_color="#9AA8B8",
                    text=cont["Hoy"], textposition="outside")
        fig.add_bar(x=NIVELES, y=cont["En 3 meses (sin acciones)"], name="En 3 meses, sin acciones", marker_color=COL_NIVEL,
                    text=cont["En 3 meses (sin acciones)"], textposition="outside")
        estilo_fig(fig, "Producto–región por nivel: hoy contra 3 meses", "Barras grises = hoy · barras de color = pronóstico sin acciones", alto=440)
        fig.update_layout(barmode="group", showlegend=False, yaxis=dict(range=[0, cont.values.max() * 1.2 if cont.values.max() else 1]))
        der.plotly_chart(fig, width="stretch")

        # 02 · Acciones recomendadas
        encabezado_seccion("02", "check", "¿Qué hacer desde este mes?",
                           "Acción recomendada para cada producto–región según su pronóstico a 3 meses y su demanda esperada")
        tarjetas = []
        for k, nombre in enumerate(ACCIONES):
            g = cierre[cierre["accion"] == k]
            top = ", ".join(g["Región"].value_counts().head(2).index) or "—"
            tarjetas.append([
                titulo_tarjeta(COL_ACCION[k], nombre),
                f'<span style="{TXT}">{ACTIVA[k]}</span>',
                cifra(f"{len(g):,}", "producto–región"),
                f'<div style="display:flex;justify-content:space-between;font-size:13px;color:{GRIS};">'
                f'<span>Valor del inventario</span><b style="color:{TINTA};font-variant-numeric:tabular-nums;">{dinero(g["valor_inv"].sum())}</b></div>',
                f'<div style="border-top:1px solid {LINEA};padding-top:8px;font-size:13px;line-height:1.45;color:{TINTA};">{QUE_HACER[k]}</div>',
                f'<span style="{TXT}">Regiones principales: <b style="color:{TINTA};">{esc(top)}</b></span>',
            ])
        st.html(fila_tarjetas(tarjetas))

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
        estilo_fig(fig, "Inventario por liberar por región", "Inventario con acción de reducir compras o transferir ($ M)", alto=500)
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
                         alto=500))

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
            izq.html(tarjeta("Resultado del pronóstico", f"{q_prod} · {q_reg}", cuerpo, alto=400))
            probs = [fila[f"p_{n}"] for n in NIVELES]
            fig = go.Figure(go.Bar(x=NIVELES, y=[p * 100 for p in probs], marker_color=COL_NIVEL,
                                   marker_opacity=[1 if i == k else .35 for i in range(4)],
                                   text=[f"{p:.0%}" for p in probs], textposition="outside",
                                   hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
            estilo_fig(fig, "Probabilidad de cada nivel en 3 meses", "Qué tan seguro está el modelo de su pronóstico", alto=400, leyenda=False)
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
<div style="margin-top:36px;padding:14px 0 6px;border-top:1px solid {BORDE};font-family:{FUENTE};font-size:12.5px;color:{GRIS};line-height:1.7;">
  <div><b style="color:{TINTA};">Niveles de sobrestock</b> (meses que tardaría en venderse el inventario): Bajo hasta {CORTES[0]:.1f} · Medio {CORTES[0]:.1f} a {CORTES[1]:.1f} · Alto {CORTES[1]:.1f} a {CORTES[2]:.1f} · Crítico más de {CORTES[2]:.1f}. "Hoy" es el nivel observado en el último mes del rango; "en 3 meses" es el pronóstico de la red neuronal si no se toman acciones.</div>
  <div><b style="color:{TINTA};">Acciones:</b> Reducir compras = Alto, o Crítico con demanda esperada baja · Transferir = Crítico con demanda media o alta · Reabastecer = Bajo con demanda alta · Mantener = el resto.</div>
  <div><b style="color:{TINTA};">Cálculos:</b> ventas, unidades y cumplimiento se acumulan en el rango de fechas; el inventario (restante × precio de lista) se toma solo del último mes del rango, sin acumular meses.</div>
  <div><b style="color:{TINTA};">Fuente:</b> data_DanuStore_Equipo6_Mensual.csv. Pronóstico: red neuronal de la Etapa 5.1, que acierta 8 de cada 10 casos en datos que no vio al entrenar. Elaborado por Nexxus Consulting.</div>
</div>""")
