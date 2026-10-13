"""Mapa de rutas de importación: Origen (Canadá / EUA) -> Aduana -> Planta.

Genera `mapa_rutas_importacion.png` en esta misma carpeta.

Requisitos: geopandas, matplotlib.
Los contornos geográficos se descargan (una sola vez) a la carpeta `geo/`:
  - Natural Earth 50m (países y estados/provincias de EUA y Canadá)
  - Estados de México (github.com/angelnmara/geojson)
"""

from pathlib import Path
import urllib.request

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager, patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle

BASE = Path(__file__).resolve().parent
GEO = BASE / "geo"
SALIDA = BASE / "mapa_rutas_importacion.png"

FUENTES_GEO = {
    "countries.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
    "states.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_1_states_provinces.geojson",
    "mx.geojson": "https://raw.githubusercontent.com/angelnmara/geojson/master/mexicoHigh.json",
}

# ---------------------------------------------------------------------------
# Datos (tal cual la tabla de origen)
# ---------------------------------------------------------------------------
DATOS = [
    # planta, aduana, medio, canada, eua
    ("Aceites Grasas y Derivados", "Manzanillo", "Marítimo", 353_954_800, 0),
    ("Fabrica de Jabon La Corona", "Nuevo Laredo", "Ferroviario", 27_477_317, 41_725_148),
    ("Fabrica de Jabon La Corona", "Ciudad Juárez", "Ferroviario", 27_477_317, 9_734_303),
    ("Industrial Aceitera", "Ciudad Juárez", "Ferroviario", 8_581_821, 51_575_826),
    ("Industrial Aceitera", "Nuevo Laredo", "Ferroviario", 0, 8_688_771),
    ("Industrial Aceitera", "Manzanillo", "Marítimo", 50_600_000, 0),
    ("Industrial de Oleaginosas", "Ciudad Juárez", "Ferroviario", 9_372_714, 0),
    ("Industrial de Oleaginosas", "Manzanillo", "Marítimo", 157_417_176, 0),
    ("Industrial Patrona", "Veracruz", "Marítimo", 21_406_530, 0),
]

PLANTAS = {
    # nombre: (lon, lat, municipio/estado, CP, dirección, color)
    "Aceites Grasas y Derivados": (-103.418, 20.705, "Zapopan, Jal.", "45120",
                                   "Av. Vallarta 5106", "#E8871E"),
    "Industrial de Oleaginosas": (-103.360, 20.655, "Guadalajara, Jal.", "44900",
                                  "Calle Cerezo 1105", "#8C6D1F"),
    "Fabrica de Jabon La Corona": (-99.040, 19.600, "Ecatepec, Edo. Méx.", "55348",
                                   "Calle Carlos B. Zetina 80", "#7B3FA0"),
    "Industrial Aceitera": (-99.210, 19.535, "Tlalnepantla de Baz, Edo. Méx.", "54110",
                            "Prol. Av. Hidalgo 152", "#13896F"),
    "Industrial Patrona": (-96.935, 18.885, "Córdoba, Ver.", "94690",
                           "Calle Patrona 13", "#C2408A"),
}

ADUANAS = {
    # nombre: (lon, lat, estado, medio)
    "Ciudad Juárez": (-106.45, 31.70, "Chihuahua", "Ferroviario"),
    "Nuevo Laredo": (-99.51, 27.48, "Tamaulipas", "Ferroviario"),
    "Manzanillo": (-104.32, 19.06, "Colima", "Marítimo"),
    "Veracruz": (-96.13, 19.19, "Veracruz", "Marítimo"),
}

# Puntos de origen REFERENCIALES: la fuente solo indica el país.
ORIGENES = {
    "CAN_PAC": (-123.10, 49.28, "Canadá", "Costa Pacífico"),
    "CAN_FC": (-97.14, 49.90, "Canadá", "Red ferroviaria"),
    "CAN_ATL": (-63.57, 44.65, "Canadá", "Costa Atlántico"),
    "EUA_FC": (-94.58, 39.10, "EUA", "Red ferroviaria"),
}

COLOR_PAIS = {"Canadá": "#D7263D", "EUA": "#1D4E89"}

# Trayectorias (waypoints) de la primera etapa: origen -> aduana
TRAYECTOS_1 = {
    ("CAN_PAC", "Manzanillo"): [(-123.10, 49.28), (-126.2, 45.5), (-124.0, 37.0),
                                (-118.0, 28.5), (-110.5, 20.6), (-104.32, 19.06)],
    ("CAN_ATL", "Veracruz"): [(-63.57, 44.65), (-68.0, 39.5), (-75.5, 31.0),
                              (-79.6, 25.6), (-82.5, 23.9), (-88.0, 24.4),
                              (-93.6, 21.6), (-96.13, 19.19)],
    ("CAN_FC", "Ciudad Juárez"): [(-97.14, 49.90), (-102.5, 45.0), (-105.6, 38.5),
                                  (-106.45, 31.70)],
    ("CAN_FC", "Nuevo Laredo"): [(-97.14, 49.90), (-98.6, 43.0), (-99.3, 35.0),
                                 (-99.51, 27.48)],
    ("EUA_FC", "Ciudad Juárez"): [(-94.58, 39.10), (-99.5, 36.5), (-104.0, 33.6),
                                  (-106.45, 31.70)],
    ("EUA_FC", "Nuevo Laredo"): [(-94.58, 39.10), (-96.0, 34.5), (-98.0, 30.3),
                                 (-99.51, 27.48)],
}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def descargar_geo():
    GEO.mkdir(exist_ok=True)
    for nombre, url in FUENTES_GEO.items():
        destino = GEO / nombre
        if not destino.exists():
            urllib.request.urlretrieve(url, destino)


def catmull_rom(puntos, n=40):
    """Curva suave que pasa por todos los waypoints."""
    p = np.array(puntos, dtype=float)
    p = np.vstack([p[0], p, p[-1]])
    curva = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            curva.append(0.5 * ((2 * p1) + (-p0 + p2) * t
                                + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    curva.append(p[-2])
    return np.array(curva)


def arco(a, b, curv=0.2, n=80):
    """Arco cuadrático entre a y b; curv > 0 dobla hacia la izquierda."""
    a, b = np.array(a, float), np.array(b, float)
    m = (a + b) / 2
    d = b - a
    normal = np.array([-d[1], d[0]])
    control = m + normal * curv
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * (1 - t) * t * control + t ** 2 * b


def ancho(valor, vmax):
    return 1.6 + 9.0 * np.sqrt(valor / vmax)


def mill(v):
    return f"{v / 1e6:,.1f} M"


def estilo_linea(medio, color, lw):
    """Ferroviario: línea sólida con durmientes. Marítimo: línea discontinua."""
    if medio == "Ferroviario":
        efectos = [
            pe.Stroke(linewidth=lw + 2.2, foreground="white"),
            pe.Normal(),
            pe.withTickedStroke(angle=90, spacing=9, length=0.9,
                                linewidth=1.3, foreground="white"),
        ]
        return dict(linestyle="-", path_effects=efectos)
    efectos = [pe.Stroke(linewidth=lw + 2.2, foreground="white", alpha=0.9), pe.Normal()]
    return dict(linestyle=(0, (2.2, 1.1)), dash_capstyle="butt", path_effects=efectos)


def flecha(ax, curva, color, lw, z):
    """Punta de flecha al final de la curva."""
    fin, previo = curva[-1], curva[-6]
    ax.annotate("", xy=fin, xytext=previo, zorder=z + 1,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0,
                                mutation_scale=10 + lw * 2.2,
                                shrinkA=0, shrinkB=0))


# ---------------------------------------------------------------------------
# Figura
# ---------------------------------------------------------------------------
def main():
    descargar_geo()
    for f in font_manager.findSystemFonts():
        if "Inter" in Path(f).name:
            font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]

    paises = gpd.read_file(GEO / "countries.geojson")
    estados = gpd.read_file(GEO / "states.geojson")
    estados = estados[estados["admin"].isin(["United States of America", "Canada"])]
    mx = gpd.read_file(GEO / "mx.geojson")

    total = sum(c + e for *_, c, e in DATOS)
    total_can = sum(c for *_, c, _ in DATOS)
    total_eua = sum(e for *_, e in DATOS)

    # Agregado etapa 1: (origen_key, aduana) -> valor
    etapa1 = {}
    for _, aduana, medio, can, eua in DATOS:
        if can:
            clave = {"Manzanillo": "CAN_PAC", "Veracruz": "CAN_ATL"}.get(aduana, "CAN_FC")
            etapa1[(clave, aduana)] = etapa1.get((clave, aduana), 0) + can
        if eua:
            etapa1[("EUA_FC", aduana)] = etapa1.get(("EUA_FC", aduana), 0) + eua
    vmax = max(etapa1.values())

    fig = plt.figure(figsize=(26, 15), dpi=150, facecolor="#FFFFFF")
    ax = fig.add_axes([0.012, 0.035, 0.62, 0.87])
    ax.set_facecolor("#E4EFEA")

    # Mapa base
    paises.plot(ax=ax, color="#EDEDED", edgecolor="#B9B3A5", linewidth=0.6, zorder=1)
    resalte = paises[paises["ADMIN"].isin(["Canada", "United States of America"])]
    resalte.plot(ax=ax, color="#F8F8F8", edgecolor="#8FB8A8", linewidth=0.8, zorder=2)
    estados.boundary.plot(ax=ax, color="#CFC8BA", linewidth=0.35, zorder=2)
    mx.plot(ax=ax, color="#FFFFFF", edgecolor="#BDB5A6", linewidth=0.5, zorder=3)
    paises[paises["ADMIN"] == "Mexico"].boundary.plot(ax=ax, color="#5E574D",
                                                      linewidth=1.1, zorder=4)
    ax.set_xlim(-129, -60)
    ax.set_ylim(13, 53.5)
    ax.set_aspect(1.18)
    ax.set_xticks([]), ax.set_yticks([])
    ax.set_xlabel(""), ax.set_ylabel("")
    for s in ax.spines.values():
        s.set_color("#8FB8A8")

    # Estados de aduana resaltados
    nombres_mx = {"Chihuahua": "Chihuahua", "Tamaulipas": "Tamaulipas",
                  "Colima": "Colima", "Veracruz": "Veracruz"}
    mx[mx["name"].isin(nombres_mx)].plot(ax=ax, color="#EEF6E0", edgecolor="#BDB5A6",
                                         linewidth=0.5, zorder=3)

    texto_halo = [pe.withStroke(linewidth=3.2, foreground="white")]
    for txt, lon, lat, size in [("CANADÁ", -112, 52.2, 20), ("ESTADOS UNIDOS", -114.5, 38.8, 18),
                                ("MÉXICO", -107.5, 24.6, 18),
                                ("Océano\nPacífico", -104.5, 15.6, 13),
                                ("Golfo de\nMéxico", -91.0, 25.6, 12),
                                ("Océano\nAtlántico", -66.5, 31.0, 13)]:
        oceano = "Océano" in txt or "Golfo" in txt
        ax.text(lon, lat, txt, fontsize=size, color="#4F8A72" if oceano else "#7A8A82",
                style="italic" if oceano else "normal",
                fontweight="normal" if oceano else "bold", ha="center", va="center",
                alpha=0.95, zorder=5)

    # ---------------- Etapa 1: Origen -> Aduana ----------------
    orden = sorted(etapa1.items(), key=lambda kv: -kv[1])
    posiciones_etq = {
        ("CAN_PAC", "Manzanillo"): (-123.2, 33.2),
        ("CAN_ATL", "Veracruz"): (-75.2, 29.0),
        ("CAN_FC", "Ciudad Juárez"): (-107.6, 42.4),
        ("CAN_FC", "Nuevo Laredo"): (-95.0, 45.6),
        ("EUA_FC", "Ciudad Juárez"): (-101.9, 37.2),
        ("EUA_FC", "Nuevo Laredo"): (-93.0, 32.8),
    }
    for (clave, aduana), valor in orden:
        lon0, lat0, pais, _ = ORIGENES[clave]
        medio = ADUANAS[aduana][3]
        color = COLOR_PAIS[pais]
        lw = ancho(valor, vmax)
        curva = catmull_rom(TRAYECTOS_1[(clave, aduana)])
        ax.plot(curva[:, 0], curva[:, 1], color=color, lw=lw, solid_capstyle="butt",
                zorder=10, alpha=0.95, **estilo_linea(medio, color, lw))
        flecha(ax, curva, color, lw, 11)
        ex, ey = posiciones_etq[(clave, aduana)]
        ax.text(ex, ey, f"{pais} → {aduana}\n{medio} · {mill(valor)}",
                fontsize=10.5, color=color, fontweight="bold", ha="center", va="center",
                zorder=30,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=color, lw=1.2, alpha=0.95))

    # Nodos de origen
    for clave, (lon, lat, pais, desc) in ORIGENES.items():
        ax.scatter(lon, lat, s=420, color=COLOR_PAIS[pais], edgecolor="white",
                   linewidth=2.5, zorder=20, marker="o")
        ax.scatter(lon, lat, s=90, color="white", zorder=21)
        dx, ha = {"CAN_PAC": (1.2, "left"), "CAN_FC": (1.3, "left"),
                  "CAN_ATL": (-1.3, "right"), "EUA_FC": (1.3, "left")}[clave]
        dy = {"EUA_FC": -1.0}.get(clave, 1.2)
        ax.text(lon + dx, lat + dy, f"ORIGEN {pais.upper()}*\n{desc}", fontsize=11,
                fontweight="bold", color=COLOR_PAIS[pais], ha=ha, va="center",
                zorder=22, path_effects=texto_halo)

    # ---------------- Etapa 2: Aduana -> Planta ----------------
    curvaturas = {
        ("Ciudad Juárez", "Fabrica de Jabon La Corona"): -0.20,
        ("Ciudad Juárez", "Industrial Aceitera"): -0.12,
        ("Ciudad Juárez", "Industrial de Oleaginosas"): 0.10,
        ("Nuevo Laredo", "Fabrica de Jabon La Corona"): -0.16,
        ("Nuevo Laredo", "Industrial Aceitera"): 0.10,
        ("Manzanillo", "Aceites Grasas y Derivados"): 0.35,
        ("Manzanillo", "Industrial de Oleaginosas"): -0.35,
        ("Manzanillo", "Industrial Aceitera"): -0.10,
        ("Veracruz", "Industrial Patrona"): 0.35,
    }
    vmax2 = max(c + e for *_, c, e in DATOS)
    for planta, aduana, medio, can, eua in sorted(DATOS, key=lambda r: -(r[3] + r[4])):
        a = ADUANAS[aduana][:2]
        b = PLANTAS[planta][:2]
        color = PLANTAS[planta][5]
        lw = 0.6 * ancho(can + eua, vmax2)
        curva = arco(a, b, curvaturas[(aduana, planta)])
        ax.plot(curva[:, 0], curva[:, 1], color=color, lw=lw, zorder=12, alpha=0.95,
                solid_capstyle="butt", **estilo_linea(medio, color, lw))
        flecha(ax, curva, color, lw, 12)

    # Nodos de aduana
    for nombre, (lon, lat, edo, medio) in ADUANAS.items():
        marcador = "s" if medio == "Ferroviario" else "D"
        ax.scatter(lon, lat, s=330, marker=marcador, color="#222222",
                   edgecolor="#F5C400", linewidth=2.6, zorder=24)
        desp = {"Ciudad Juárez": (-1.6, 0.9, "right"), "Nuevo Laredo": (1.1, 0.1, "left"),
                "Manzanillo": (-1.0, -0.9, "right"), "Veracruz": (1.0, 0.5, "left")}[nombre]
        icono = "Ferroviario" if medio == "Ferroviario" else "Marítimo"
        ax.text(lon + desp[0], lat + desp[1], f"ADUANA {nombre.upper()}\n{edo} · {icono}",
                fontsize=10.5, fontweight="bold", color="#222222", ha=desp[2], va="center",
                zorder=25, path_effects=texto_halo)

    # Nodos de planta (mapa general)
    for planta, (lon, lat, *_rest, color) in PLANTAS.items():
        ax.scatter(lon, lat, s=150, marker="o", color=color, edgecolor="white",
                   linewidth=1.8, zorder=26)

    # Recuadro de zoom
    zx0, zx1, zy0, zy1 = -104.8, -95.4, 18.0, 21.6
    ax.add_patch(Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0, fill=False, ec="#333333",
                           lw=1.2, ls="--", zorder=27))
    ax.text(zx1 + 0.3, zy0 - 0.25, "Ver detalle  ➜", fontsize=10, color="#333333",
            ha="left", va="top", zorder=27, path_effects=texto_halo)

    # ---------------- Leyenda en el mapa ----------------
    leg_items = [
        Line2D([0], [0], color=COLOR_PAIS["Canadá"], lw=6, label="Origen Canadá"),
        Line2D([0], [0], color=COLOR_PAIS["EUA"], lw=6, label="Origen EUA"),
        Line2D([0], [0], color="#555555", lw=5,
               path_effects=estilo_linea("Ferroviario", "#555555", 5)["path_effects"],
               label="Ferroviario (línea con durmientes)"),
        Line2D([0], [0], color="#555555", lw=5, linestyle=(0, (2.2, 1.1)),
               label="Marítimo (línea discontinua)"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="#222222",
               markeredgecolor="#F5C400", markeredgewidth=2, markersize=13,
               label="Aduana ferroviaria"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#222222",
               markeredgecolor="#F5C400", markeredgewidth=2, markersize=12,
               label="Aduana marítima (puerto)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#999999",
               markeredgecolor="white", markersize=13, label="Planta (color por empresa)"),
    ]
    leg = ax.legend(handles=leg_items, loc="lower left", fontsize=11, frameon=True,
                    title="Simbología", title_fontsize=12, borderpad=1.0,
                    labelspacing=0.9, handlelength=3.2, bbox_to_anchor=(0.005, 0.01))
    leg.get_frame().set_edgecolor("#8FB8A8")
    leg.set_zorder(40)
    ax.text(0.995, 0.012,
            "Grosor de línea proporcional al volumen importado.\n"
            "Etapa 1 (Origen → Aduana) en color de país · Etapa 2 (Aduana → Planta) en color de planta.\n"
            "* Punto de origen referencial: la fuente solo indica el país (Canadá / EUA).",
            transform=ax.transAxes, fontsize=9.5, color="#4A4A4A", ha="right", va="bottom",
            zorder=40, bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="#8FB8A8", lw=0.8))

    # ---------------- Encabezado ----------------
    fig.text(0.012, 0.965, "Rutas de importación: Origen → Aduana → Planta",
             fontsize=28, fontweight="bold", color="#006643", va="center")
    fig.text(0.012, 0.928,
             "Flujos desde Canadá y EUA, aduana de entrada a México, medio de transporte "
             "y planta de destino",
             fontsize=15, color="#555555", va="center")

    # ---------------- Panel derecho ----------------
    px = 0.645
    # KPIs
    kpis = [("Total importado", total, "#1E1E1E"),
            ("Desde Canadá", total_can, COLOR_PAIS["Canadá"]),
            ("Desde EUA", total_eua, COLOR_PAIS["EUA"])]
    kw = 0.108
    for i, (titulo, valor, color) in enumerate(kpis):
        x = px + i * (kw + 0.008)
        fig.patches.append(FancyBboxPatch((x, 0.83), kw, 0.09, boxstyle="round,pad=0.004",
                                          transform=fig.transFigure, fc="#F8F8F8",
                                          ec="#006643", lw=1))
        fig.text(x + 0.008, 0.897, titulo, fontsize=12, color="#555555")
        fig.text(x + 0.008, 0.862, f"{valor:,.0f}", fontsize=19, fontweight="bold",
                 color=color)
        if titulo != "Total importado":
            fig.text(x + 0.008, 0.838, f"{valor / total:.1%} del total", fontsize=11,
                     color=color)
        else:
            fc = sum(c + e for _, _, m, c, e in DATOS if m == "Ferroviario") / total
            fig.text(x + 0.008, 0.838, f"Ferroviario {fc:.1%} · Marítimo {1 - fc:.1%}",
                     fontsize=10, color="#555555")

    # Zoom
    axz = fig.add_axes([px, 0.475, 0.34, 0.335])
    axz.set_facecolor("#E4EFEA")
    paises.plot(ax=axz, color="#EDEDED", edgecolor="#B9B3A5", linewidth=0.6, zorder=1)
    mx.plot(ax=axz, color="#FFFFFF", edgecolor="#BDB5A6", linewidth=0.7, zorder=2)
    for _, fila in mx.iterrows():
        if fila["name"] in ("Jalisco", "Colima", "México", "Veracruz", "Ciudad de México"):
            c = fila.geometry.representative_point()
            if zx0 < c.x < zx1 and zy0 < c.y < zy1:
                axz.text(c.x, c.y - 0.25, fila["name"], fontsize=9, color="#A39C8F",
                         ha="center", style="italic", zorder=3)
    axz.set_xlim(zx0, zx1)
    axz.set_ylim(zy0, zy1)
    axz.set_aspect(1.05)
    axz.set_xticks([]), axz.set_yticks([])
    axz.set_xlabel(""), axz.set_ylabel("")
    for s in axz.spines.values():
        s.set_color("#333333"), s.set_linestyle("--")
    axz.set_title("Detalle: llegada a plantas (centro de México)", fontsize=13,
                  fontweight="bold", loc="left", color="#006643", pad=6)

    entradas_zoom = {
        # flujos que entran desde fuera del recuadro: (aduana, planta) -> punto de entrada
        ("Ciudad Juárez", "Industrial de Oleaginosas"): (-103.9, 21.6),
        ("Ciudad Juárez", "Industrial Aceitera"): (-100.4, 21.6),
        ("Ciudad Juárez", "Fabrica de Jabon La Corona"): (-99.6, 21.6),
        ("Nuevo Laredo", "Industrial Aceitera"): (-98.9, 21.6),
        ("Nuevo Laredo", "Fabrica de Jabon La Corona"): (-98.3, 21.6),
    }
    for planta, aduana, medio, can, eua in sorted(DATOS, key=lambda r: -(r[3] + r[4])):
        color = PLANTAS[planta][5]
        lw = 0.6 * ancho(can + eua, vmax2)
        b = PLANTAS[planta][:2]
        if (aduana, planta) in entradas_zoom:
            a = entradas_zoom[(aduana, planta)]
            curva = arco(a, b, 0.12 if planta != "Industrial de Oleaginosas" else -0.1)
            etq = f"desde {aduana}"
        else:
            a = ADUANAS[aduana][:2]
            curv = {("Manzanillo", "Aceites Grasas y Derivados"): 0.30,
                    ("Manzanillo", "Industrial de Oleaginosas"): -0.30,
                    ("Manzanillo", "Industrial Aceitera"): -0.12,
                    ("Veracruz", "Industrial Patrona"): 0.30}[(aduana, planta)]
            curva = arco(a, b, curv)
            etq = None
        axz.plot(curva[:, 0], curva[:, 1], color=color, lw=lw, zorder=10,
                 solid_capstyle="butt", **estilo_linea(medio, color, lw))
        flecha(axz, curva, color, lw, 10)
        if etq:
            vertical = planta != "Industrial de Oleaginosas"
            axz.text(a[0] + (0.13 if vertical else 0.1), a[1] - 0.08, etq, fontsize=8,
                     color=color, ha="center" if vertical else "left", va="top",
                     rotation=90 if vertical else 0,
                     zorder=12, path_effects=texto_halo)

    for nombre in ("Manzanillo", "Veracruz"):
        lon, lat, edo, medio = ADUANAS[nombre]
        axz.scatter(lon, lat, s=230, marker="D", color="#222222", edgecolor="#F5C400",
                    linewidth=2.2, zorder=20)
        axz.text(lon + (0.0 if nombre == "Manzanillo" else -0.1),
                 lat - 0.22 if nombre == "Manzanillo" else lat + 0.22,
                 f"Aduana {nombre}", fontsize=10, fontweight="bold",
                 ha="center" if nombre == "Manzanillo" else "right",
                 va="top" if nombre == "Manzanillo" else "bottom", zorder=21,
                 path_effects=texto_halo)

    etiquetas_planta = {
        "Aceites Grasas y Derivados": (-104.7, 20.95, "left"),
        "Industrial de Oleaginosas": (-103.15, 20.25, "left"),
        "Fabrica de Jabon La Corona": (-98.75, 19.95, "left"),
        "Industrial Aceitera": (-100.0, 19.0, "center"),
        "Industrial Patrona": (-97.7, 18.35, "center"),
    }
    for planta, (lon, lat, mun, cp, dire, color) in PLANTAS.items():
        axz.scatter(lon, lat, s=200, color=color, edgecolor="white", linewidth=2, zorder=22)
        tx, ty, ha = etiquetas_planta[planta]
        axz.annotate(f"{planta}\n{dire}, {mun}", xy=(lon, lat), xytext=(tx, ty),
                     fontsize=9.5, fontweight="bold", color=color, ha=ha, va="center",
                     zorder=23,
                     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color, lw=1),
                     arrowprops=dict(arrowstyle="-", color=color, lw=1))

    # Tabla de flujos
    axt = fig.add_axes([px, 0.035, 0.34, 0.405])
    axt.axis("off")
    axt.set_xlim(0, 1)
    axt.set_ylim(0, 1)
    axt.text(0, 0.985, "Detalle de cada ruta", fontsize=13, fontweight="bold",
             color="#006643", va="top")
    cols = [(0.0, "Planta (destino)", "left"), (0.30, "Aduana · medio", "left"),
            (0.715, "Canadá", "right"), (0.845, "EUA", "right"), (0.995, "Total", "right")]
    yh = 0.905
    for x, t, ha in cols:
        axt.text(x, yh, t, fontsize=10.5, fontweight="bold", color="#555555", ha=ha,
                 va="center")
    axt.plot([0, 1], [yh - 0.03, yh - 0.03], color="#8FB8A8", lw=1)
    filas = sorted(DATOS, key=lambda r: (r[0], -(r[3] + r[4])))
    dy = 0.084
    barra_max = max(c + e for *_, c, e in DATOS)
    for i, (planta, aduana, medio, can, eua) in enumerate(filas):
        y = yh - 0.075 - i * dy
        color = PLANTAS[planta][5]
        if i % 2 == 0:
            axt.add_patch(Rectangle((0, y - dy / 2), 1, dy, color="#F8F8F8", zorder=0))
        axt.add_patch(Rectangle((0, y - 0.022), 0.008, 0.044, color=color))
        axt.text(0.018, y, planta, fontsize=10, color="#1E1E1E", va="center")
        sim = "■ " if medio == "Ferroviario" else "◆ "
        axt.text(0.30, y, f"{sim}{aduana} · {medio}", fontsize=10, color="#333333",
                 va="center")
        axt.text(0.715, y, f"{can:,.0f}" if can else "—", fontsize=10,
                 color=COLOR_PAIS["Canadá"], ha="right", va="center")
        axt.text(0.845, y, f"{eua:,.0f}" if eua else "—", fontsize=10,
                 color=COLOR_PAIS["EUA"], ha="right", va="center")
        axt.text(0.995, y, f"{can + eua:,.0f}", fontsize=10, fontweight="bold",
                 color="#1E1E1E", ha="right", va="center")
        # mini barra apilada Canadá/EUA
        largo = 0.135 * (can + eua) / barra_max
        x0 = 0.86
        axt.add_patch(Rectangle((x0, y - 0.033), largo * can / (can + eua), 0.012,
                                color=COLOR_PAIS["Canadá"], alpha=0.8))
        axt.add_patch(Rectangle((x0 + largo * can / (can + eua), y - 0.033),
                                largo * eua / (can + eua), 0.012,
                                color=COLOR_PAIS["EUA"], alpha=0.8))
    yt = yh - 0.075 - len(filas) * dy + dy / 2 - 0.01
    axt.plot([0, 1], [yt, yt], color="#8FB8A8", lw=1)
    axt.text(0.018, yt - 0.035, "TOTAL", fontsize=10.5, fontweight="bold", va="center")
    axt.text(0.715, yt - 0.035, f"{total_can:,.0f}", fontsize=10.5, fontweight="bold",
             color=COLOR_PAIS["Canadá"], ha="right", va="center")
    axt.text(0.845, yt - 0.035, f"{total_eua:,.0f}", fontsize=10.5, fontweight="bold",
             color=COLOR_PAIS["EUA"], ha="right", va="center")
    axt.text(0.995, yt - 0.035, f"{total:,.0f}", fontsize=10.5, fontweight="bold",
             ha="right", va="center")

    for eje in (ax, axz):
        eje.set_xlabel(""), eje.set_ylabel("")
    # Franja de marca: verde corporativo con filete verde lima
    fig.patches.append(Rectangle((0, 0.994), 1, 0.006, transform=fig.transFigure,
                                 color="#006643"))
    fig.patches.append(Rectangle((0, 0.991), 1, 0.003, transform=fig.transFigure,
                                 color="#91C73E"))
    fig.savefig(SALIDA, dpi=150, facecolor=fig.get_facecolor())
    print(f"Imagen generada: {SALIDA}")


if __name__ == "__main__":
    main()
