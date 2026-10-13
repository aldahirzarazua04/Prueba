"""Versión 2: rutas de importación trazadas sobre la red ferroviaria real.

Genera `mapa_rutas_ferroviarias.png` en esta misma carpeta.
Los corredores (operadores y puntos de paso) provienen de la investigación
documentada en `rutas_ferroviarias.py`; el trazado sigue las vías de
Natural Earth 10m (Norteamérica).
"""

from pathlib import Path
import textwrap

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager, patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle
from shapely.geometry import LineString

from mapa_rutas_importacion import (ADUANAS, COLOR_PAIS, DATOS, GEO, PLANTAS, ancho,
                                    catmull_rom, descargar_geo, estilo_linea, mill)
from rutas_ferroviarias import CORREDORES, trazar_corredores

SALIDA = Path(__file__).resolve().parent / "mapa_rutas_ferroviarias.png"

# Etapa 1 ferroviaria: corredor -> (país, aduana)
ETAPA1_FC = {
    "CAN-NLD": ("Canadá", "Nuevo Laredo"),
    "CAN-CJS": ("Canadá", "Ciudad Juárez"),
    "EUA-NLD": ("EUA", "Nuevo Laredo"),
    "EUA-CJS": ("EUA", "Ciudad Juárez"),
}
# Separación lateral (pt) para que no se encimen corredores que comparten vía
DESPLAZ_1 = {"CAN-NLD": -3.5, "CAN-CJS": 3.5, "EUA-NLD": -3.0, "EUA-CJS": 3.0}

# Etapa 2: (aduana, planta) -> corredor y desplazamiento lateral (pt)
ETAPA2 = {
    ("Ciudad Juárez", "Industrial Aceitera"): ("CJS-VDM", 0.0),
    ("Ciudad Juárez", "Fabrica de Jabon La Corona"): ("CJS-VDM", 4.8),
    ("Ciudad Juárez", "Industrial de Oleaginosas"): ("CJS-GDL", -4.4),
    ("Nuevo Laredo", "Fabrica de Jabon La Corona"): ("NLD-VDM", 9.8),
    ("Nuevo Laredo", "Industrial Aceitera"): ("NLD-VDM", 14.4),
    ("Manzanillo", "Aceites Grasas y Derivados"): ("ZLO-GDL", 0.0),
    ("Manzanillo", "Industrial de Oleaginosas"): ("ZLO-GDL", 7.5),
    ("Manzanillo", "Industrial Aceitera"): ("ZLO-VDM", -6.8),
    ("Veracruz", "Industrial Patrona"): ("VER-COR", 0.0),
}

MARITIMO = {
    ("Canadá", "Manzanillo"): ("Vancouver / Prince Rupert", (-123.10, 49.28),
                               [(-123.10, 49.28), (-126.2, 45.5), (-124.0, 37.0),
                                (-118.0, 28.5), (-110.5, 20.6), (-104.31, 19.05)]),
    ("Canadá", "Veracruz"): ("Halifax / río San Lorenzo", (-63.57, 44.65),
                             [(-63.57, 44.65), (-68.0, 39.5), (-75.5, 31.0),
                              (-79.6, 25.6), (-82.5, 23.9), (-88.0, 24.4),
                              (-93.6, 21.6), (-96.13, 19.20)]),
}

ORIGEN_FC = {
    "Canadá": ((-104.61, 50.45), "Praderas canadienses\n(Regina, SK)"),
    "EUA": ((-94.58, 39.10), "Medio Oeste\n(Kansas City)"),
}

HALO = [pe.withStroke(linewidth=3.2, foreground="white")]


def desplazar(curva, puntos, ax):
    """Desplaza lateralmente una polilínea `puntos` (pt) en coordenadas de datos."""
    if not puntos:
        return curva
    bbox = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    grados_por_pt = (x1 - x0) / (bbox.width * 72 / ax.figure.dpi)
    linea = LineString(curva).simplify(grados_por_pt * 1.5)
    off = linea.offset_curve(puntos * grados_por_pt, join_style="round", quad_segs=4)
    if off.geom_type != "LineString" or off.is_empty:
        return curva
    return np.asarray(off.coords)


def dibujar_flujo(ax, curva, color, lw, medio, z, con_flecha=True):
    ax.plot(curva[:, 0], curva[:, 1], color=color, lw=lw, zorder=z,
            solid_capstyle="butt", solid_joinstyle="round", **estilo_linea(medio, color, lw))
    if con_flecha:
        fin = curva[-1]
        d = np.hypot(*(curva - fin).T)
        previo = curva[np.argmax(d > (ax.get_xlim()[1] - ax.get_xlim()[0]) * 0.012) or -2]
        ax.annotate("", xy=fin, xytext=previo, zorder=z + 1,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=0,
                                    mutation_scale=10 + lw * 2.2, shrinkA=0, shrinkB=0))


def mapa_base(ax, paises, estados, mx, vias, extension, aspecto):
    ax.set_facecolor("#E4EFEA")
    paises.plot(ax=ax, color="#EDEDED", edgecolor="#B9B3A5", linewidth=0.6, zorder=1)
    paises[paises["ADMIN"].isin(["Canada", "United States of America"])].plot(
        ax=ax, color="#F8F8F8", edgecolor="#8FB8A8", linewidth=0.8, zorder=2)
    if estados is not None:
        estados.boundary.plot(ax=ax, color="#D6CFC2", linewidth=0.35, zorder=2)
    mx.plot(ax=ax, color="#FFFFFF", edgecolor="#C9C1B3", linewidth=0.5, zorder=3)
    paises[paises["ADMIN"] == "Mexico"].boundary.plot(ax=ax, color="#5E574D",
                                                      linewidth=1.1, zorder=4)
    vias.plot(ax=ax, color="#A9A196", linewidth=0.45, alpha=0.55, zorder=5)
    ax.set_xlim(extension[0], extension[1])
    ax.set_ylim(extension[2], extension[3])
    ax.set_aspect(aspecto)
    ax.set_xticks([]), ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#8FB8A8")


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
    rutas, vias, faltantes = trazar_corredores()

    total = sum(c + e for *_, c, e in DATOS)
    total_can = sum(c for *_, c, _ in DATOS)
    total_eua = sum(e for *_, e in DATOS)

    etapa1 = {}
    for _, aduana, medio, can, eua in DATOS:
        for pais, v in (("Canadá", can), ("EUA", eua)):
            if v:
                etapa1[(pais, aduana)] = etapa1.get((pais, aduana), 0) + v
    vmax = max(etapa1.values())
    vmax2 = max(c + e for *_, c, e in DATOS)

    fig = plt.figure(figsize=(26, 21), dpi=150, facecolor="#FFFFFF")
    fig.text(0.012, 0.976, "Rutas de importación sobre la red ferroviaria real",
             fontsize=28, fontweight="bold", color="#006643", va="center")
    fig.text(0.012, 0.952,
             "Origen (Canadá / EUA) → aduana de entrada → planta · corredores y operadores "
             "según investigación de fuentes públicas",
             fontsize=15, color="#555555", va="center")

    # ======================= MAPA PRINCIPAL =======================
    ax = fig.add_axes([0.012, 0.285, 0.62, 0.65])
    mapa_base(ax, paises, estados, mx, vias, (-129, -60, 13, 53.5), 1.18)
    for txt, lon, lat, size in [("CANADÁ", -114, 53.0, 20), ("ESTADOS UNIDOS", -114.5, 40.0, 18),
                                ("MÉXICO", -108.5, 24.0, 18)]:
        ax.text(lon, lat, txt, fontsize=size, color="#7A8A82", fontweight="bold",
                ha="center", va="center", zorder=6, path_effects=HALO)
    for txt, lon, lat in [("Océano\nPacífico", -104.5, 15.6), ("Golfo de\nMéxico", -91.0, 25.6),
                          ("Océano\nAtlántico", -66.5, 31.0)]:
        ax.text(lon, lat, txt, fontsize=12.5, color="#4F8A72", style="italic",
                ha="center", va="center", zorder=6)

    # --- Etapa 1 marítima
    for (pais, aduana), (puerto, (lon, lat), wps) in MARITIMO.items():
        v = etapa1[(pais, aduana)]
        lw = ancho(v, vmax)
        dibujar_flujo(ax, catmull_rom(wps), COLOR_PAIS[pais], lw, "Marítimo", 10)
        ax.scatter(lon, lat, s=420, color=COLOR_PAIS[pais], edgecolor="white", lw=2.5, zorder=20)
        ax.scatter(lon, lat, s=90, color="white", zorder=21)
        ha, dx = ("left", 1.2) if aduana == "Manzanillo" else ("right", -1.3)
        ax.text(lon + dx, lat + 1.2, f"ORIGEN CANADÁ*\nPuerto {puerto}", fontsize=10.5,
                fontweight="bold", color=COLOR_PAIS[pais], ha=ha, va="center", zorder=22,
                path_effects=HALO)

    # --- Etapa 1 ferroviaria (sobre vías reales)
    for clave, (pais, aduana) in sorted(ETAPA1_FC.items(),
                                        key=lambda kv: -etapa1[kv[1]]):
        v = etapa1[(pais, aduana)]
        lw = ancho(v, vmax)
        curva = desplazar(rutas[clave], DESPLAZ_1[clave], ax)
        dibujar_flujo(ax, curva, COLOR_PAIS[pais], lw, "Ferroviario", 10)
    for pais, ((lon, lat), desc) in ORIGEN_FC.items():
        ax.scatter(lon, lat, s=420, color=COLOR_PAIS[pais], edgecolor="white", lw=2.5, zorder=20)
        ax.scatter(lon, lat, s=90, color="white", zorder=21)
        ax.text(lon + (1.3 if pais == "Canadá" else 2.6), lat + (1.3 if pais == "Canadá" else 0.9),
                f"ORIGEN {pais.upper()}*\n{desc}", fontsize=10.5, fontweight="bold",
                color=COLOR_PAIS[pais], ha="left", va="center", zorder=22, path_effects=HALO)

    etiquetas_1 = {
        ("Canadá", "Manzanillo"): (-123.0, 33.2),
        ("Canadá", "Veracruz"): (-74.8, 29.0),
        ("Canadá", "Ciudad Juárez"): (-110.6, 36.4),
        ("Canadá", "Nuevo Laredo"): (-88.6, 35.6),
        ("EUA", "Ciudad Juárez"): (-103.0, 39.6),
        ("EUA", "Nuevo Laredo"): (-103.4, 30.0),
    }
    medio_aduana = {a: ADUANAS[a][3] for a in ADUANAS}
    for (pais, aduana), (ex, ey) in etiquetas_1.items():
        ax.text(ex, ey, f"{pais} → {aduana}\n{medio_aduana[aduana]} · {mill(etapa1[(pais, aduana)])}",
                fontsize=10, color=COLOR_PAIS[pais], fontweight="bold", ha="center",
                va="center", zorder=30,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=COLOR_PAIS[pais], lw=1.2))

    # Operadores sobre el mapa
    operadores = [("CPKC", -99.0, 47.0), ("CPKC (ex-KCS)", -91.4, 33.4), ("BNSF", -102.9, 33.9),
                  ("UP · línea Tucumcari", -97.4, 37.0), ("UP", -96.2, 31.4),
                  ("Ferromex", -103.4, 27.9), ("CPKC de México", -98.6, 23.6)]
    for txt, lon, lat in operadores:
        ax.text(lon, lat, txt, fontsize=9.5, style="italic", fontweight="bold", color="#3B3B3B",
                ha="center", va="center", zorder=31,
                bbox=dict(boxstyle="round,pad=0.25", fc="#FFF6CC", ec="#C9A400", lw=0.8))

    # --- Etapa 2 (aduana -> planta)
    for planta, aduana, medio, can, eua in sorted(DATOS, key=lambda r: -(r[3] + r[4])):
        corredor, off = ETAPA2[(aduana, planta)]
        color = PLANTAS[planta][5]
        lw = 0.6 * ancho(can + eua, vmax2)
        curva = desplazar(rutas[corredor], off * 0.55, ax)
        dibujar_flujo(ax, curva, color, lw, "Ferroviario", 12, con_flecha=False)

    for nombre, (lon, lat, edo, medio) in ADUANAS.items():
        ax.scatter(lon, lat, s=330, marker="s" if medio == "Ferroviario" else "D",
                   color="#222222", edgecolor="#F5C400", linewidth=2.6, zorder=24)
        dx, dy, ha = {"Ciudad Juárez": (-1.6, 0.9, "right"), "Nuevo Laredo": (1.1, 0.5, "left"),
                      "Manzanillo": (-1.0, -0.9, "right"), "Veracruz": (1.0, 0.5, "left")}[nombre]
        ax.text(lon + dx, lat + dy, f"ADUANA {nombre.upper()}\n{edo} · {medio}", fontsize=10.5,
                fontweight="bold", color="#222222", ha=ha, va="center", zorder=25,
                path_effects=HALO)
    for planta, (lon, lat, *_r, color) in PLANTAS.items():
        ax.scatter(lon, lat, s=150, color=color, edgecolor="white", linewidth=1.8, zorder=26)

    zx0, zx1, zy0, zy1 = -104.9, -95.7, 18.3, 22.4
    ax.add_patch(Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0, fill=False, ec="#333333",
                           lw=1.2, ls="--", zorder=27))
    ax.text(zx1 + 0.3, zy0 - 0.25, "Ver detalle  ➜", fontsize=10, color="#333333",
            ha="left", va="top", zorder=27, path_effects=HALO)

    leg_items = [
        Line2D([0], [0], color=COLOR_PAIS["Canadá"], lw=6, label="Origen Canadá"),
        Line2D([0], [0], color=COLOR_PAIS["EUA"], lw=6, label="Origen EUA"),
        Line2D([0], [0], color="#555555", lw=5,
               path_effects=estilo_linea("Ferroviario", "#555555", 5)["path_effects"],
               label="Ferroviario (con durmientes)"),
        Line2D([0], [0], color="#555555", lw=5, linestyle=(0, (2.2, 1.1)), label="Marítimo"),
        Line2D([0], [0], color="#A9A196", lw=1, label="Red ferroviaria (Natural Earth)"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="#222222",
               markeredgecolor="#F5C400", markeredgewidth=2, markersize=13,
               label="Aduana ferroviaria"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#222222",
               markeredgecolor="#F5C400", markeredgewidth=2, markersize=12,
               label="Aduana marítima (puerto)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#999999",
               markeredgecolor="white", markersize=13, label="Planta (color por empresa)"),
    ]
    leg = ax.legend(handles=leg_items, loc="lower left", fontsize=10.5, title="Simbología",
                    title_fontsize=12, borderpad=0.9, labelspacing=0.8, handlelength=3.2,
                    bbox_to_anchor=(0.005, 0.01))
    leg.get_frame().set_edgecolor("#8FB8A8")
    leg.set_zorder(40)
    ax.text(0.995, 0.012,
            "Grosor de línea proporcional al volumen importado.\n"
            "Etapa 1 (Origen → Aduana) en color de país · Etapa 2 (Aduana → Planta) en color de planta.\n"
            "Las líneas paralelas son flujos que comparten la misma vía (separados para leerlos).\n"
            "* Punto de origen referencial: la fuente solo indica el país.",
            transform=ax.transAxes, fontsize=9.5, color="#4A4A4A", ha="right", va="bottom",
            zorder=40, bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="#8FB8A8", lw=0.8))

    # ======================= PANEL DERECHO =======================
    px = 0.645
    kw = 0.108
    fc = sum(c + e for _, _, m, c, e in DATOS if m == "Ferroviario") / total
    kpis = [("Total importado", total, "#1E1E1E", f"Ferroviario {fc:.1%} · Marítimo {1 - fc:.1%}"),
            ("Desde Canadá", total_can, COLOR_PAIS["Canadá"], f"{total_can / total:.1%} del total"),
            ("Desde EUA", total_eua, COLOR_PAIS["EUA"], f"{total_eua / total:.1%} del total")]
    for i, (titulo, valor, color, sub) in enumerate(kpis):
        x = px + i * (kw + 0.008)
        fig.patches.append(FancyBboxPatch((x, 0.868), kw, 0.066, boxstyle="round,pad=0.004",
                                          transform=fig.transFigure, fc="#F8F8F8",
                                          ec="#006643", lw=1))
        fig.text(x + 0.008, 0.918, titulo, fontsize=12, color="#555555")
        fig.text(x + 0.008, 0.892, f"{valor:,.0f}", fontsize=19, fontweight="bold", color=color)
        fig.text(x + 0.008, 0.874, sub, fontsize=10 if i == 0 else 11,
                 color="#555555" if i == 0 else color)

    # --- Zoom
    axz = fig.add_axes([px, 0.575, 0.34, 0.265])
    mapa_base(axz, paises, None, mx, vias, (zx0, zx1, zy0, zy1), 1.05)
    axz.set_title("Detalle: corredores del Bajío y llegada a plantas", fontsize=13,
                  fontweight="bold", loc="left", color="#006643", pad=6)
    for planta, aduana, medio, can, eua in sorted(DATOS, key=lambda r: -(r[3] + r[4])):
        corredor, off = ETAPA2[(aduana, planta)]
        color = PLANTAS[planta][5]
        lw = 0.6 * ancho(can + eua, vmax2)
        curva = desplazar(rutas[corredor], off, axz)
        dibujar_flujo(axz, curva, color, lw, "Ferroviario", 10)
    for ciudad, (lon, lat), ha, dy in [
            ("Irapuato", (-101.35, 20.67), "center", 0.33), ("Querétaro", (-100.39, 20.59), "center", -0.37),
            ("Celaya", (-100.81, 20.52), "center", -0.37), ("León", (-101.68, 21.12), "center", 0.0),
            ("Aguascalientes", (-102.29, 21.88), "right", 0.0), ("San Luis Potosí", (-100.98, 22.15), "left", 0.0),
            ("Ocotlán", (-102.77, 20.35), "center", -0.33), ("La Piedad", (-102.03, 20.35), "center", -0.33),
            ("Colima", (-103.72, 19.24), "left", 0.0), ("Cd. Guzmán", (-103.46, 19.70), "left", 0.0),
            ("Huehuetoca", (-99.20, 19.83), "left", 0.0)]:
        axz.text(lon + (0.15 if ha == "left" else -0.15 if ha == "right" else 0), lat + dy,
                 ciudad, fontsize=8.5, color="#4A4A4A", ha=ha, va="center", zorder=30,
                 path_effects=HALO)
    for nombre in ("Manzanillo", "Veracruz"):
        lon, lat, edo, medio = ADUANAS[nombre]
        axz.scatter(lon, lat, s=230, marker="D", color="#222222", edgecolor="#F5C400",
                    linewidth=2.2, zorder=20)
        axz.text(lon + (0.15 if nombre == "Manzanillo" else -0.1),
                 lat - 0.25 if nombre == "Manzanillo" else lat + 0.28,
                 f"Aduana {nombre}", fontsize=10, fontweight="bold",
                 ha="left" if nombre == "Manzanillo" else "right",
                 va="top" if nombre == "Manzanillo" else "bottom", zorder=21,
                 path_effects=HALO)
    etiquetas_planta = {
        "Aceites Grasas y Derivados": (-104.75, 21.55, "left"),
        "Industrial de Oleaginosas": (-104.75, 20.95, "left"),
        "Fabrica de Jabon La Corona": (-98.6, 21.3, "left"),
        "Industrial Aceitera": (-100.2, 18.75, "center"),
        "Industrial Patrona": (-97.0, 18.45, "center"),
    }
    for planta, (lon, lat, mun, cp, dire, color) in PLANTAS.items():
        axz.scatter(lon, lat, s=200, color=color, edgecolor="white", linewidth=2, zorder=22)
        tx, ty, ha = etiquetas_planta[planta]
        axz.annotate(f"{planta}\n{dire}, {mun}", xy=(lon, lat), xytext=(tx, ty), fontsize=9,
                     fontweight="bold", color=color, ha=ha, va="center", zorder=23,
                     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color, lw=1),
                     arrowprops=dict(arrowstyle="-", color=color, lw=1))
    for eje in (ax, axz):
        eje.set_xlabel(""), eje.set_ylabel("")

    # --- Tabla de rutas por planta
    axt = fig.add_axes([px, 0.285, 0.34, 0.255])
    axt.axis("off")
    axt.set_xlim(0, 1), axt.set_ylim(0, 1)
    axt.text(0, 1.0, "Volumen por ruta", fontsize=13, fontweight="bold", color="#006643", va="top")
    cols = [(0.0, "Planta (destino)", "left"), (0.30, "Aduana · medio", "left"),
            (0.715, "Canadá", "right"), (0.845, "EUA", "right"), (0.995, "Total", "right")]
    yh = 0.9
    for x, t, ha in cols:
        axt.text(x, yh, t, fontsize=10, fontweight="bold", color="#555555", ha=ha, va="center")
    axt.plot([0, 1], [yh - 0.04, yh - 0.04], color="#8FB8A8", lw=1)
    filas = sorted(DATOS, key=lambda r: (r[0], -(r[3] + r[4])))
    dy = 0.082
    for i, (planta, aduana, medio, can, eua) in enumerate(filas):
        y = yh - 0.09 - i * dy
        if i % 2 == 0:
            axt.add_patch(Rectangle((0, y - dy / 2), 1, dy, color="#F8F8F8", zorder=0))
        axt.add_patch(Rectangle((0, y - 0.025), 0.008, 0.05, color=PLANTAS[planta][5]))
        axt.text(0.018, y, planta, fontsize=9.5, va="center")
        axt.text(0.30, y, f"{'■' if medio == 'Ferroviario' else '◆'} {aduana} · {medio}",
                 fontsize=9.5, color="#333333", va="center")
        axt.text(0.715, y, f"{can:,.0f}" if can else "—", fontsize=9.5,
                 color=COLOR_PAIS["Canadá"], ha="right", va="center")
        axt.text(0.845, y, f"{eua:,.0f}" if eua else "—", fontsize=9.5,
                 color=COLOR_PAIS["EUA"], ha="right", va="center")
        axt.text(0.995, y, f"{can + eua:,.0f}", fontsize=9.5, fontweight="bold",
                 ha="right", va="center")
    yt = yh - 0.09 - len(filas) * dy + dy / 2
    axt.plot([0, 1], [yt, yt], color="#8FB8A8", lw=1)
    for x, v, c in [(0.715, total_can, COLOR_PAIS["Canadá"]), (0.845, total_eua, COLOR_PAIS["EUA"]),
                    (0.995, total, "#1E1E1E")]:
        axt.text(x, yt - 0.04, f"{v:,.0f}", fontsize=10, fontweight="bold", color=c,
                 ha="right", va="center")
    axt.text(0.018, yt - 0.04, "TOTAL", fontsize=10, fontweight="bold", va="center")

    # ======================= PANEL INFERIOR: CORREDORES =======================
    axc = fig.add_axes([0.012, 0.012, 0.976, 0.255])
    axc.axis("off")
    axc.set_xlim(0, 1), axc.set_ylim(0, 1)
    axc.add_patch(Rectangle((0, 0), 1, 1, fc="#F8F8F8", ec="#006643", lw=1, zorder=0))
    axc.text(0.01, 0.955, "Corredores identificados (operador · puntos de paso · nivel de evidencia)",
             fontsize=14, fontweight="bold", color="#006643", va="top")
    titulos = {
        "CAN-NLD": ("Canadá → Nuevo Laredo", COLOR_PAIS["Canadá"]),
        "CAN-CJS": ("Canadá → Cd. Juárez", COLOR_PAIS["Canadá"]),
        "EUA-NLD": ("EUA → Nuevo Laredo", COLOR_PAIS["EUA"]),
        "EUA-CJS": ("EUA → Cd. Juárez", COLOR_PAIS["EUA"]),
        "NLD-VDM": ("Nuevo Laredo → Ecatepec / Tlalnepantla", "#333333"),
        "CJS-VDM": ("Cd. Juárez → Ecatepec / Tlalnepantla", "#333333"),
        "CJS-GDL": ("Cd. Juárez → Guadalajara", "#333333"),
        "ZLO-GDL": ("Manzanillo → Zapopan / Guadalajara", "#333333"),
        "ZLO-VDM": ("Manzanillo → Tlalnepantla", "#333333"),
        "VER-COR": ("Veracruz → Córdoba", "#333333"),
    }
    notas = {
        "CAN-NLD": "Servicio de grano en línea única de CPKC; cruza por su puente en Laredo.",
        "CAN-CJS": "BNSF y UP entregan a Ferromex en El Paso; el punto de intercambio en "
                   "Kansas City es inferido.",
        "EUA-NLD": "UP es la ruta más corta del Medio Oeste a Laredo; CPKC por Kansas City "
                   "es la alternativa.",
        "EUA-CJS": "Alternativa: BNSF por Amarillo–Clovis–Belen.",
        "NLD-VDM": "Troncal confirmada; Ferrovalle (terminal de Pantaco) hace la última milla.",
        "CJS-VDM": "Antiguo Ferrocarril Central; hay derechos de paso Ferromex–CPKC en Querétaro.",
        "CJS-GDL": "El tren baja hasta Irapuato: el atajo Aguascalientes–Guadalajara "
                   "nunca se terminó (Forbes).",
        "ZLO-GDL": "Línea Manzanillo–Guadalajara (1908). El último tramo también puede ser "
                   "en camión.",
        "ZLO-VDM": "Por Guadalajara–Irapuato–Querétaro; también puede ser en camión.",
        "VER-COR": "Ferrosur, integrada a Ferromex. KCSM también tiene acceso a Veracruz.",
    }
    claves = list(titulos)
    for i, clave in enumerate(claves):
        col = 0 if i < 4 else 1 if i < 7 else 2
        fila = i if i < 4 else i - 4 if i < 7 else i - 7
        x = 0.01 + col * 0.333
        y = 0.875 - fila * 0.205
        titulo, color = titulos[clave]
        puntos, operador, nivel = CORREDORES[clave]
        etiqueta = "CONFIRMADO" if nivel == "confirmado" else "PROBABLE"
        axc.text(x, y, titulo, fontsize=11.5, fontweight="bold", color=color, va="top")
        axc.text(x + 0.315, y, etiqueta, fontsize=8.5, fontweight="bold", ha="right", va="top",
                 color="white",
                 bbox=dict(boxstyle="round,pad=0.25", lw=0,
                           fc="#2E7D32" if nivel == "confirmado" else "#C77700"))
        axc.text(x, y - 0.045, operador, fontsize=10, style="italic", color="#3B3B3B", va="top")
        recorrido = " – ".join(p.replace(" ND", "").replace(" MN", "").replace(" KS", "")
                               for p in puntos)
        axc.text(x, y - 0.08, textwrap.fill(recorrido, 112), fontsize=8.6, color="#333333",
                 va="top", linespacing=1.3)
        axc.text(x, y - 0.15, textwrap.fill(notas[clave], 115), fontsize=8.4, color="#6B6B6B",
                 va="top")

    # Notas marítimas, fuentes y huecos de la red en la tercera columna
    x, y = 0.01 + 2 * 0.333, 0.875 - 3 * 0.205
    axc.text(x, y, "Marítimo", fontsize=11.5, fontweight="bold", color=COLOR_PAIS["Canadá"], va="top")
    axc.text(x, y - 0.045,
             "Vancouver / Prince Rupert → Manzanillo: costa del Pacífico.\n"
             "Halifax / San Lorenzo → Veracruz: Atlántico, estrecho de Florida y Golfo.",
             fontsize=8.6, color="#333333", va="top")
    huecos = ", ".join(f"{a}–{b}" for a, b in sorted(faltantes))
    axc.text(0.01, 0.012,
             "Fuentes: perfil de CPKC (Iowa DOT); Federal Register 2006 (STB); Trains; Railway Age; "
             "FreightWaves; Forbes México; El Financiero; Expansión; OpenStreetMap Wiki. "
             "Red de vías: Natural Earth 10m.\n"
             f"Tramos sin vía en la base de datos (dibujados como recta entre ciudades): {huecos}. "
             "Los corredores son las rutas más probables según fuentes públicas, no el itinerario "
             "operativo real de cada embarque.",
             fontsize=8.6, color="#6B6B6B", va="bottom")

    # Franja de marca: verde corporativo con filete verde lima
    fig.patches.append(Rectangle((0, 0.994), 1, 0.006, transform=fig.transFigure,
                                 color="#006643"))
    fig.patches.append(Rectangle((0, 0.991), 1, 0.003, transform=fig.transFigure,
                                 color="#91C73E"))
    fig.savefig(SALIDA, dpi=150, facecolor=fig.get_facecolor())
    print(f"Imagen generada: {SALIDA}")


if __name__ == "__main__":
    main()
