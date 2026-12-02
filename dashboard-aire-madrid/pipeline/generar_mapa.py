#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generador ÚNICO de geometría real (OpenStreetMap) para el dashboard.

Solo hace falta ejecutarlo para REGENERAR la geometría; el pipeline diario
(actualizar_datos.py) no lo necesita, solo lee el JSON que produce.

Produce:
  ../data/mapa_base.json          mapa base vectorial (carreteras, agua, parques...)
  calles_geometria.json           geometría real de las 16 calles del pronóstico

Requisitos (solo para este script):  pip install pyshp
Datos de entrada (extractos de BBBike para Madrid, derivados de OpenStreetMap):
  - Shapefile (carreteras, ferrocarril, ríos):
      https://download.bbbike.org/osm/bbbike/Madrid/Madrid.osm.shp.zip   (descomprimir)
  - GeoJSON comprimido (parques y masas de agua con multipolígonos correctos; en el
    shapefile los multipolígonos como El Retiro o la Casa de Campo vienen corruptos):
      https://download.bbbike.org/osm/bbbike/Madrid/Madrid.osm.geojson.xz  (NO descomprimir)

Uso:
  python3 generar_mapa.py RUTA/Madrid-shp/shape RUTA/Madrid.osm.geojson.xz

Datos © colaboradores de OpenStreetMap, licencia ODbL
(https://www.openstreetmap.org/copyright).
"""
import json
import lzma
import math
import os
import sys
from collections import defaultdict

import shapefile  # pyshp

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from actualizar_datos import CALLES  # polilíneas manuales: solo se usan como ancla de proximidad

SAL_MAPA = os.path.join(AQUI, "..", "data", "mapa_base.json")
SAL_CALLES = os.path.join(AQUI, "calles_geometria.json")

BBOX = (40.355, -3.775, 40.505, -3.595)          # lat_min, lon_min, lat_max, lon_max
MARGEN = 0.004                                   # margen al recortar líneas (grados)
LAT0 = 40.42
M_LAT = 111200.0
M_LON = 111200.0 * math.cos(math.radians(LAT0))

# Tolerancias Douglas-Peucker (metros)
TOL_MAPA = 8.0
TOL_CALLES = 5.0
MIN_HA = 1.0                                     # superficie mínima de parques
MIN_HA_AGUA = 0.5                                # superficie mínima de masas de agua

# Tipos de vía admitidos para las calles del pronóstico (sin aceras, servicios ni enlaces)
TIPOS_CALLE = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified",
               "residential", "living_street"}

# id -> nombres OSM exactos (normalizados, ver norm())
NOMBRES = {
    "gran-via": ["Gran Vía", "Calle de Gran Vía", "Calle Gran Vía"],
    "castellana": ["Paseo de la Castellana"],
    "alcala": ["Calle de Alcalá"],
    "princesa": ["Calle de la Princesa"],
    "serrano": ["Calle de Serrano"],
    "prado-recoletos": ["Paseo del Prado", "Paseo de Recoletos"],
    "atocha": ["Calle de Atocha"],
    "mayor": ["Calle Mayor"],
    "bravo-murillo": ["Calle de Bravo Murillo"],
    "arturo-soria": ["Calle de Arturo Soria", "Calle Arturo Soria"],
    "avenida-america": ["Avenida de América"],
    "toledo": ["Calle de Toledo"],
    "odonnell": ["Calle de O'Donnell"],
    "doctor-esquerdo": ["Calle del Doctor Esquerdo", "Calle Doctor Esquerdo"],
    "extremadura": ["Paseo de Extremadura"],
}
RADIO_ANCLA_M = 500.0   # un tramo se acepta si queda a <500 m del trazado manual


def norm(s):
    return (s or "").replace("’", "'").replace("´", "'").strip().lower()


# ---------------------------------------------------------------- Geometría
def a_xy(p):
    """(lon, lat) -> metros locales."""
    return (p[0] * M_LON, p[1] * M_LAT)


def dp(pts, tol):
    """Douglas-Peucker iterativo sobre puntos (lon, lat); tolerancia en metros."""
    n = len(pts)
    if n <= 2:
        return list(pts)
    xy = [a_xy(p) for p in pts]
    keep = [False] * n
    keep[0] = keep[-1] = True
    pila = [(0, n - 1)]
    while pila:
        i, j = pila.pop()
        if j <= i + 1:
            continue
        (x1, y1), (x2, y2) = xy[i], xy[j]
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        mx, md = -1.0, -1
        for k in range(i + 1, j):
            x, y = xy[k]
            if l2 == 0:
                d = math.hypot(x - x1, y - y1)
            else:
                t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / l2))
                d = math.hypot(x - x1 - t * dx, y - y1 - t * dy)
            if d > mx:
                mx, md = d, k
        if mx > tol:
            keep[md] = True
            pila.append((i, md))
            pila.append((md, j))
    return [p for p, k in zip(pts, keep) if k]


def longitud_m(pts):
    return sum(math.hypot((pts[i + 1][0] - pts[i][0]) * M_LON, (pts[i + 1][1] - pts[i][1]) * M_LAT)
               for i in range(len(pts) - 1))


def en_caja(p, caja, m=0.0):
    return caja[0] - m <= p[1] <= caja[2] + m and caja[1] - m <= p[0] <= caja[3] + m


def recortar(pts, caja, m=MARGEN):
    """Divide la polilínea en tramos que quedan dentro de la caja (con margen)."""
    tr, act = [], []
    for p in pts:
        if en_caja(p, caja, m):
            act.append(p)
        else:
            if len(act) > 1:
                tr.append(act)
            act = []
    if len(act) > 1:
        tr.append(act)
    return tr


def clave(p):
    return (round(p[0], 6), round(p[1], 6))


def unir(lineas):
    """Encadena polilíneas que comparten extremo (solo donde confluyen exactamente 2)."""
    lineas = [list(l) for l in lineas if len(l) > 1]
    ext = defaultdict(list)
    for i, l in enumerate(lineas):
        ext[clave(l[0])].append(i)
        ext[clave(l[-1])].append(i)
    usado = [False] * len(lineas)
    res = []
    for i in range(len(lineas)):
        if usado[i]:
            continue
        usado[i] = True
        cur = lineas[i]
        for sentido in (0, 1):
            while True:
                k = clave(cur[-1])
                c = [j for j in ext[k] if not usado[j]]
                if len(ext[k]) != 2 or len(c) != 1:
                    break
                j = c[0]
                usado[j] = True
                nl = lineas[j]
                if clave(nl[0]) != k:
                    nl = nl[::-1]
                cur = cur + nl[1:]
            cur = cur[::-1]
        res.append(cur)
    return res


def componentes(lineas):
    """Agrupa líneas por conectividad de extremos; devuelve lista de listas de índices."""
    padre = list(range(len(lineas)))

    def f(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    ext = {}
    for i, l in enumerate(lineas):
        for p in (l[0], l[-1]):
            k = clave(p)
            if k in ext:
                padre[f(i)] = f(ext[k])
            else:
                ext[k] = i
    g = defaultdict(list)
    for i in range(len(lineas)):
        g[f(i)].append(i)
    return list(g.values())


def dist_a_polilinea_m(p, poli):
    """Distancia (m) de un punto (lon, lat) a una polilínea manual [[lat, lon], ...]."""
    px, py = a_xy(p)
    mejor = 1e18
    for i in range(len(poli) - 1):
        x1, y1 = a_xy((poli[i][1], poli[i][0]))
        x2, y2 = a_xy((poli[i + 1][1], poli[i + 1][0]))
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
        mejor = min(mejor, math.hypot(px - x1 - t * dx, py - y1 - t * dy))
    return mejor


def area_ha(anillo):
    s = 0.0
    for i in range(len(anillo) - 1):
        x1, y1 = a_xy(anillo[i])
        x2, y2 = a_xy(anillo[i + 1])
        s += x1 * y2 - x2 * y1
    return s / 2 / 10000.0   # >0 antihorario, <0 horario


def redondea(pts):
    """[(lon, lat)] -> [[lat, lon]] a 5 decimales, sin duplicados consecutivos."""
    out = []
    for lon, lat in pts:
        q = [round(lat, 5), round(lon, 5)]
        if not out or out[-1] != q:
            out.append(q)
    return out


def partes(shp):
    pts = shp.points
    idx = list(shp.parts) + [len(pts)]
    return [pts[idx[i]:idx[i + 1]] for i in range(len(shp.parts))]


def toca_caja(shp, caja):
    b = shp.bbox  # lon_min, lat_min, lon_max, lat_max
    return not (b[2] < caja[1] or b[0] > caja[3] or b[3] < caja[0] or b[1] > caja[2])


# ---------------------------------------------------------------- Capas
def procesar_carreteras(ruta):
    r = shapefile.Reader(os.path.join(ruta, "roads"), encoding="utf-8")
    campos = [f[0] for f in r.fields[1:]]
    iname, iref, itype = campos.index("name"), campos.index("ref"), campos.index("type")
    capas = defaultdict(list)
    calles = {cid: [] for cid in NOMBRES}
    nombre_a_id = {norm(n): cid for cid, ns in NOMBRES.items() for n in ns}
    m30 = []
    for sr in r.iterShapeRecords():
        shp, rec = sr.shape, sr.record
        tipo, nombre, ref = rec[itype], rec[iname] or "", rec[iref] or ""
        if not toca_caja(shp, BBOX):
            continue
        # --- capas del mapa base
        capa = None
        if tipo in ("motorway", "trunk", "motorway_link", "trunk_link"):
            capa = "autovias"
        elif tipo in ("primary", "primary_link"):
            capa = "principales"
        elif tipo in ("secondary", "tertiary", "secondary_link", "tertiary_link"):
            capa = "secundarias"
        elif tipo in ("residential", "unclassified", "living_street"):
            capa = "locales"
        for parte in partes(shp):
            if capa:
                capas[capa].extend(recortar(parte, BBOX))
            # --- calles del pronóstico (sin recortar al centro: caja completa)
            cid = nombre_a_id.get(norm(nombre))
            if cid and tipo in TIPOS_CALLE:
                calles[cid].extend(recortar(parte, BBOX, 0.0))
            if ref == "M-30" and tipo in ("motorway", "trunk") and not norm(nombre).startswith("calzada lateral"):
                m30.extend(recortar(parte, BBOX, 0.0))
    calles["m-30"] = m30
    return capas, calles


def seleccionar_calles(crudas):
    """Une tramos, conserva solo componentes conectados cercanos al trazado manual."""
    ancla = {c[0]: c[3] for c in CALLES}
    nombres = {c[0]: c[1] for c in CALLES}
    salida, resumen = {}, []
    for cid, ancla_pts in ancla.items():
        tramos = crudas.get(cid, [])
        if not tramos:
            resumen.append((cid, 0, 0.0))
            continue
        comps = componentes(tramos)
        elegidos = []
        for comp in comps:
            if any(dist_a_polilinea_m(p, ancla_pts) <= RADIO_ANCLA_M for i in comp for p in tramos[i]):
                elegidos.extend(tramos[i] for i in comp)
        if not elegidos:
            resumen.append((cid, 0, 0.0))
            continue
        lineas = unir(elegidos)
        lineas = [dp(l, TOL_CALLES) for l in lineas]
        lineas = [redondea(l) for l in lineas if len(l) > 1]
        km = sum(longitud_m([(p[1], p[0]) for p in l]) for l in lineas) / 1000.0
        salida[cid] = {"nombre": nombres[cid], "lineas": lineas}
        resumen.append((cid, len(elegidos), km))
    return salida, resumen


def simplificar_lineas(lineas, tol):
    out = []
    for l in unir(lineas):
        l2 = redondea(dp(l, tol))
        if len(l2) > 1:
            out.append(l2)
    return out


def recortar_poligono(anillo, caja):
    """Sutherland-Hodgman contra la caja (lon, lat); para relleno basta con esto."""
    lat0, lon0, lat1, lon1 = caja
    bordes = [(0, lon0, True), (0, lon1, False), (1, lat0, True), (1, lat1, False)]
    pts = anillo
    for eje, val, minimo in bordes:
        if not pts:
            break
        dentro = (lambda p: p[eje] >= val) if minimo else (lambda p: p[eje] <= val)
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            if dentro(b):
                if not dentro(a):
                    out.append(corte(a, b, eje, val))
                out.append(b)
            elif dentro(a):
                out.append(corte(a, b, eje, val))
        pts = out
    return pts


def corte(a, b, eje, val):
    t = (val - a[eje]) / (b[eje] - a[eje])
    return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))


def poligonos_geojson(ruta_xz):
    """Lee el GeoJSON (una feature por línea) y devuelve (parques, agua):
    listas de (nombre, hectáreas, anillo exterior [(lon, lat)...])."""
    parques, agua = [], []
    with lzma.open(ruta_xz, "rt", encoding="utf-8") as fh:
        for linea in fh:
            if '"Polygon"' not in linea[:60] and '"MultiPolygon"' not in linea[:60]:
                continue
            f = json.loads(linea.rstrip().rstrip(","))
            p, g = f["properties"], f["geometry"]
            es_agua = p.get("natural") == "water"
            es_parque = (p.get("leisure") in ("park", "garden") or
                         p.get("landuse") in ("forest", "recreation_ground", "village_green", "meadow", "grass") or
                         p.get("natural") == "wood")
            if not (es_agua or es_parque):
                continue
            polis = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            for poli in polis:
                an = [tuple(q) for q in poli[0]]          # anillo exterior (se ignoran huecos)
                if not toca_caja(type("S", (), {"bbox": (min(q[0] for q in an), min(q[1] for q in an),
                                                         max(q[0] for q in an), max(q[1] for q in an))}), BBOX):
                    continue
                ha = abs(area_ha(an))
                (agua if es_agua else parques).append((p.get("name") or "", ha, an))
    return [x for x in parques if x[1] >= MIN_HA], [x for x in agua if x[1] >= MIN_HA_AGUA]


def anillo_a_json(anillo, tol):
    rec = recortar_poligono(anillo[:-1], BBOX)
    if len(rec) < 3:
        return None
    s = dp(rec, tol)
    if len(s) < 3:
        return None
    return redondea(s)


def centroide(anillo):
    a = d = 0.0
    cx = cy = 0.0
    for i in range(len(anillo) - 1):
        x1, y1 = anillo[i]
        x2, y2 = anillo[i + 1]
        c = x1 * y2 - x2 * y1
        a += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    return (cx / (3 * a), cy / (3 * a)) if a else anillo[0]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ruta, ruta_geojson = sys.argv[1], sys.argv[2]

    print("Carreteras...")
    capas_v, crudas = procesar_carreteras(ruta)
    capas = {}
    for nombre in ("autovias", "principales", "secundarias", "locales"):
        capas[nombre] = simplificar_lineas(capas_v[nombre], TOL_MAPA)

    print("Calles del pronóstico...")
    calles, resumen = seleccionar_calles(crudas)
    for cid, nt, km in resumen:
        print("  %-16s tramos OSM: %4d  longitud: %6.2f km%s" % (cid, nt, km, "" if nt else "   <-- NO ENCONTRADA"))

    print("Ferrocarril y agua...")
    r = shapefile.Reader(os.path.join(ruta, "railways"), encoding="utf-8")
    campos = [f[0] for f in r.fields[1:]]
    it = campos.index("type")
    fc = []
    for sr in r.iterShapeRecords():
        if sr.record[it] == "rail" and toca_caja(sr.shape, BBOX):
            for p in partes(sr.shape):
                fc.extend(recortar(p, BBOX))
    capas["ferrocarril"] = simplificar_lineas(fc, TOL_MAPA)

    r = shapefile.Reader(os.path.join(ruta, "waterways"), encoding="utf-8")
    campos = [f[0] for f in r.fields[1:]]
    iname, it = campos.index("name"), campos.index("type")
    rio = []
    for sr in r.iterShapeRecords():
        n, t = sr.record[iname] or "", sr.record[it]
        if t == "river" and "manzanares" in norm(n) and toca_caja(sr.shape, BBOX):
            for p in partes(sr.shape):
                rio.extend(recortar(p, BBOX))
    capas["rio"] = simplificar_lineas(rio, TOL_MAPA)

    print("Parques y agua (GeoJSON, tarda unos segundos)...")
    parques, agua = poligonos_geojson(ruta_geojson)
    capas["agua"] = [a for a in (anillo_a_json(an, TOL_MAPA) for _, _, an in agua) if a]
    capas["parques"] = [a for a in (anillo_a_json(an, TOL_MAPA) for _, _, an in parques) if a]

    # ---- Etiquetas: parques por nombre OSM (posición = centroide del mayor polígono)
    def mayor(nombre_osm):
        c = [(ha, an) for n, ha, an in parques if norm(n) == norm(nombre_osm)]
        if not c:
            return None
        lon, lat = centroide(max(c, key=lambda x: x[0])[1])
        return round(lat, 4), round(lon, 4)
    etiquetas = []
    for texto, osm in (("Retiro", "Parque del Retiro"), ("Casa de Campo", "Casa de Campo"),
                       ("Parque del Oeste", "Parque del Oeste"), ("Madrid Río", "Madrid Río"),
                       ("Parque Juan Carlos I", "Parque Juan Carlos I"),
                       ("Parque Tierno Galván", "Parque de Enrique Tierno Galván")):
        pos = mayor(osm)
        if pos:
            etiquetas.append({"texto": texto, "lat": pos[0], "lon": pos[1], "tipo": "parque"})
        else:
            print("  AVISO: parque no encontrado para etiqueta: " + osm)
    # Río: punto real de la geometría más cercano a lat 40.395
    if capas["rio"]:
        pr = min((p for l in capas["rio"] for p in l), key=lambda p: abs(p[0] - 40.395))
        etiquetas.append({"texto": "Río Manzanares", "lat": pr[0], "lon": pr[1], "tipo": "agua"})
    # Lugares de referencia (coordenadas conocidas, redondeadas)
    for texto, lat, lon in (("Sol", 40.4169, -3.7035), ("Plaza de España", 40.4234, -3.7122),
                            ("Cibeles", 40.4193, -3.6931), ("Atocha", 40.4065, -3.6895),
                            ("Plaza de Castilla", 40.4657, -3.6886), ("Chamartín", 40.4720, -3.6826),
                            ("Moncloa", 40.4350, -3.7190), ("Nuevos Ministerios", 40.4465, -3.6925),
                            ("Las Ventas", 40.4325, -3.6636), ("Legazpi", 40.3912, -3.6953)):
        etiquetas.append({"texto": texto, "lat": lat, "lon": lon, "tipo": "lugar"})

    mapa = {"bbox": list(BBOX), "capas": capas, "etiquetas": etiquetas}
    os.makedirs(os.path.dirname(os.path.abspath(SAL_MAPA)), exist_ok=True)
    with open(SAL_MAPA, "w", encoding="utf-8") as fh:
        json.dump(mapa, fh, ensure_ascii=False, separators=(",", ":"))
    with open(SAL_CALLES, "w", encoding="utf-8") as fh:
        json.dump(calles, fh, ensure_ascii=False, separators=(",", ":"))
    print("\nmapa_base.json: %.2f MB | calles_geometria.json: %.0f KB" % (
        os.path.getsize(SAL_MAPA) / 1e6, os.path.getsize(SAL_CALLES) / 1e3))
    for k, v in capas.items():
        print("  capa %-12s %6d elementos, %8d puntos" % (k, len(v), sum(len(x) for x in v)))
    print("  etiquetas: %d" % len(etiquetas))


if __name__ == "__main__":
    main()
