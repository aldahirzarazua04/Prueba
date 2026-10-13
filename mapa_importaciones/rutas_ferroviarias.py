"""Trazado de corredores sobre la red ferroviaria real (Natural Earth 10m, Norteamérica).

Cada corredor se define con una secuencia de puntos de paso (ciudades / empalmes
documentados en la investigación). Entre cada par de puntos se calcula el camino
más corto sobre la red de vías, de modo que la línea resultante sigue las vías reales.
"""

from pathlib import Path
import urllib.request

import geopandas as gpd
import networkx as nx
import numpy as np
from shapely.geometry import MultiLineString

GEO = Path(__file__).resolve().parent / "geo"
URL_VIAS = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
            "geojson/ne_10m_railroads_north_america.geojson")

# Puntos de paso (lon, lat)
P = {
    # Canadá / EUA
    "Regina": (-104.61, 50.45), "Portal ND": (-102.55, 48.99), "Harvey ND": (-99.94, 47.77),
    "Enderlin ND": (-97.60, 46.62), "Glenwood MN": (-95.39, 45.65),
    "Minneapolis": (-93.20, 44.97), "La Crescent": (-91.30, 43.83),
    "Davenport": (-90.58, 41.52), "Ottumwa": (-92.41, 41.02), "Kansas City": (-94.58, 39.10),
    "Pittsburg KS": (-94.70, 37.41), "Heavener": (-94.60, 34.89), "Shreveport": (-93.75, 32.52),
    "Beaumont": (-94.10, 30.08), "Houston": (-95.37, 29.76), "Victoria": (-97.00, 28.80),
    "Robstown": (-97.67, 27.79), "Laredo": (-99.51, 27.51),
    "Emporia": (-96.18, 38.40), "Amarillo": (-101.83, 35.22), "Clovis": (-103.20, 34.40),
    "Vaughn": (-105.21, 34.60), "Belen": (-106.78, 34.66), "Socorro": (-106.89, 34.06),
    "El Paso": (-106.49, 31.76),
    "Topeka": (-95.68, 39.05), "Herington": (-96.94, 38.67), "Liberal": (-100.92, 37.04),
    "Dalhart": (-102.52, 36.06), "Tucumcari": (-103.72, 35.17), "Santa Rosa": (-104.68, 34.94),
    "Carrizozo": (-105.88, 33.64), "Alamogordo": (-105.96, 32.90),
    "Parsons": (-95.26, 37.34), "Fort Worth": (-97.33, 32.75), "Taylor": (-97.41, 30.57),
    "San Antonio": (-98.49, 29.42),
    # México
    "Nuevo Laredo": (-99.52, 27.48), "Monterrey": (-100.31, 25.67), "Saltillo": (-101.00, 25.42),
    "San Luis Potosí": (-100.98, 22.15), "Querétaro": (-100.39, 20.59),
    "San Juan del Río": (-99.99, 20.39), "Huehuetoca": (-99.20, 19.83),
    "Lechería": (-99.18, 19.62), "Ciudad Juárez": (-106.48, 31.74), "Chihuahua": (-106.07, 28.63),
    "Jiménez": (-104.92, 27.13), "Torreón": (-103.45, 25.54), "Zacatecas": (-102.58, 22.77),
    "Aguascalientes": (-102.29, 21.88), "Lagos de Moreno": (-101.93, 21.36),
    "León": (-101.43, 20.94), "Irapuato": (-101.35, 20.67), "Celaya": (-100.81, 20.52),
    "Pénjamo": (-101.72, 20.43), "La Piedad": (-102.03, 20.35), "Ocotlán": (-102.77, 20.35),
    "Guadalajara": (-103.35, 20.66), "Manzanillo": (-104.31, 19.05), "Colima": (-103.72, 19.24),
    "Ciudad Guzmán": (-103.46, 19.70), "Veracruz": (-96.13, 19.20),
    "Paso del Macho": (-96.72, 19.00), "Córdoba": (-96.93, 18.88),
}

# Corredores: nombre -> (puntos de paso, operadores, nivel de evidencia)
CORREDORES = {
    "CAN-NLD": (["Regina", "Portal ND", "Harvey ND", "Enderlin ND", "Glenwood MN",
                 "Minneapolis", "La Crescent", "Davenport", "Ottumwa", "Kansas City",
                 "Pittsburg KS", "Heavener", "Shreveport", "Beaumont", "Houston",
                 "Victoria", "Robstown", "Laredo"],
                "CPKC (línea única Canadá–México)", "confirmado"),
    "CAN-CJS": (["Regina", "Portal ND", "Harvey ND", "Enderlin ND", "Glenwood MN",
                 "Minneapolis", "La Crescent", "Davenport", "Ottumwa", "Kansas City",
                 "Emporia", "Amarillo", "Clovis", "Vaughn", "Belen", "Socorro", "El Paso"],
                "CPKC → intercambio en Kansas City → BNSF", "probable"),
    "EUA-NLD": (["Kansas City", "Parsons", "Fort Worth", "Taylor", "San Antonio", "Laredo"],
                "Union Pacific", "probable"),
    "EUA-CJS": (["Kansas City", "Topeka", "Herington", "Liberal", "Dalhart", "Tucumcari",
                 "Santa Rosa", "Carrizozo", "Alamogordo", "El Paso"],
                "Union Pacific (línea Tucumcari)", "probable"),
    "NLD-VDM": (["Nuevo Laredo", "Monterrey", "Saltillo", "San Luis Potosí", "Querétaro",
                 "San Juan del Río", "Huehuetoca", "Lechería"],
                "CPKC de México + Ferrovalle (última milla)", "confirmado"),
    "CJS-VDM": (["Ciudad Juárez", "Chihuahua", "Jiménez", "Torreón", "Zacatecas",
                 "Aguascalientes", "Lagos de Moreno", "León", "Irapuato", "Celaya",
                 "Querétaro", "San Juan del Río", "Huehuetoca", "Lechería"],
                "Ferromex + Ferrovalle (última milla)", "confirmado"),
    "CJS-GDL": (["Ciudad Juárez", "Chihuahua", "Jiménez", "Torreón", "Zacatecas",
                 "Aguascalientes", "Lagos de Moreno", "León", "Irapuato", "Pénjamo",
                 "La Piedad", "Ocotlán", "Guadalajara"],
                "Ferromex (baja hasta Irapuato)", "confirmado"),
    "ZLO-GDL": (["Manzanillo", "Colima", "Ciudad Guzmán", "Guadalajara"],
                "Ferromex (o camión)", "probable"),
    "ZLO-VDM": (["Manzanillo", "Colima", "Ciudad Guzmán", "Guadalajara", "Ocotlán",
                 "La Piedad", "Pénjamo", "Irapuato", "Celaya", "Querétaro",
                 "San Juan del Río", "Huehuetoca", "Lechería"],
                "Ferromex + Ferrovalle (o camión)", "probable"),
    "VER-COR": (["Veracruz", "Paso del Macho", "Córdoba"],
                "Ferrosur / Ferromex (o camión)", "probable"),
}


def _grafo():
    destino = GEO / "ne_10m_railroads_north_america.geojson"
    if not destino.exists():
        GEO.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL_VIAS, destino)
    vias = gpd.read_file(destino)
    g = nx.Graph()
    for geom in vias.geometry:
        for ln in (geom.geoms if isinstance(geom, MultiLineString) else [geom]):
            c = [(round(x, 3), round(y, 3)) for x, y in ln.coords]
            for a, b in zip(c, c[1:]):
                if a != b:
                    g.add_edge(a, b, w=float(np.hypot(a[0] - b[0], a[1] - b[1])))
    # Cerrar pequeños huecos de digitalización entre tramos (< ~8 km)
    nodos = np.array(list(g.nodes))
    for n in [n for n in g.nodes if g.degree(n) == 1]:
        d = np.hypot(nodos[:, 0] - n[0], nodos[:, 1] - n[1])
        for i in np.where((d > 0) & (d < 0.08))[0]:
            m = tuple(nodos[i])
            if not g.has_edge(n, m):
                g.add_edge(n, m, w=float(d[i]) * 1.5)
    principal = max(nx.connected_components(g), key=len)
    return g.subgraph(principal).copy(), vias


def trazar_corredores():
    """Devuelve {corredor: array Nx2 (lon, lat)}, las vías y los tramos sin vía digitalizada."""
    g, vias = _grafo()
    nodos = np.array(list(g.nodes))

    def cercano(pt):
        i = np.argmin(np.hypot(nodos[:, 0] - pt[0], nodos[:, 1] - pt[1]))
        return tuple(nodos[i])

    rutas, faltantes = {}, set()
    for nombre, (puntos, *_rest) in CORREDORES.items():
        camino = [P[puntos[0]]]
        for a, b in zip(puntos, puntos[1:]):
            na, nb = cercano(P[a]), cercano(P[b])
            tramo = nx.shortest_path(g, na, nb, weight="w")
            largo = nx.path_weight(g, tramo, weight="w")
            recto = np.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1])
            if largo > 1.5 * recto + 0.3:
                # La vía no está digitalizada en la base: se une con línea recta.
                faltantes.add((a, b))
                camino.append(P[b])
            else:
                camino.extend(tramo)
                camino.append(P[b])
        rutas[nombre] = np.array(camino)
    return rutas, vias, faltantes
