#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pipeline de pronóstico de calidad del aire por calles de Madrid.

Solo biblioteca estándar. Genera ../data/pronostico.json (ver README.md).
Uso: python3 actualizar_datos.py
"""
import csv
import io
import json
import math
import os
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "data", "pronostico.json")
GEOMETRIA = os.path.join(AQUI, "calles_geometria.json")  # generado por generar_mapa.py (OpenStreetMap)

URL_ESTACIONES = "https://datos.madrid.es/egob/catalogo/212629-1-estaciones-control-aire.csv"
URL_TIEMPO_REAL = "https://datos.madrid.es/egob/catalogo/212531-10515086-calidad-aire-tiempo-real.csv"
URL_HISTORICO = ("https://datos.madrid.es/dataset/201200-0-calidad-aire-horario/resource/"
                 "201200-1-calidad-aire-horario-csv/download/201200-1-calidad-aire-horario-csv.csv")
URL_CAMS = "https://air-quality-api.open-meteo.com/v1/air-quality"
URL_METEO = "https://api.open-meteo.com/v1/forecast"

MAGNITUDES = {8: "no2", 9: "pm25", 10: "pm10", 14: "o3"}
POLS = ["no2", "pm25", "pm10", "o3"]
CAMS_VAR = {"no2": "nitrogen_dioxide", "pm25": "pm2_5", "pm10": "pm10", "o3": "ozone"}
COL_EST = {"no2": "NO2", "pm25": "PM2_5", "pm10": "PM10", "o3": "O3"}

PAST_CAMS_EST = 92      # días de CAMS pasado en puntos de estación (calibración)
PAST_REG = 42           # días de entrenamiento de la regresión
VENTANA_CALIB = 30      # días de observaciones usados para calibrar
HOLDOUT = 7             # días reservados para validar
FACTOR_MIN, FACTOR_MAX = 0.5, 3.0

CONTAMINANTES = {
    "no2": {"nombre": "Dióxido de nitrógeno", "corto": "NO₂", "unidad": "µg/m³", "tramos": [40, 90, 120, 230, 340]},
    "pm25": {"nombre": "Partículas finas", "corto": "PM2.5", "unidad": "µg/m³", "tramos": [10, 20, 25, 50, 75]},
    "pm10": {"nombre": "Partículas", "corto": "PM10", "unidad": "µg/m³", "tramos": [20, 40, 50, 100, 150]},
    "o3": {"nombre": "Ozono", "corto": "O₃", "unidad": "µg/m³", "tramos": [50, 100, 130, 240, 380]},
}

# Festivos fijos (nacionales y de la ciudad de Madrid) para el indicador de baja actividad
FESTIVOS_FIJOS = {(1, 1), (1, 6), (5, 1), (5, 2), (5, 15), (8, 15), (10, 12), (11, 1), (11, 9),
                  (12, 6), (12, 8), (12, 25)}

# Calles: polilíneas [lat, lon] aproximadas (trazado manual, solo de respaldo si falta
# calles_geometria.json con la geometría real de OpenStreetMap)
CALLES = [
    ("gran-via", "Gran Vía", "trafico", [[40.4181, -3.6980], [40.4195, -3.7012], [40.4205, -3.7050],
        [40.4207, -3.7078], [40.4214, -3.7100], [40.4225, -3.7115], [40.4233, -3.7122]]),
    ("castellana", "Paseo de la Castellana", "trafico", [[40.4252, -3.6903], [40.4350, -3.6900],
        [40.4405, -3.6908], [40.4468, -3.6925], [40.4531, -3.6883], [40.4600, -3.6890], [40.4655, -3.6893]]),
    ("alcala", "Calle de Alcalá", "trafico", [[40.4170, -3.7036], [40.4193, -3.6931], [40.4200, -3.6888],
        [40.4237, -3.6780], [40.4297, -3.6636]]),
    ("princesa", "Calle de la Princesa", "trafico", [[40.4233, -3.7122], [40.4262, -3.7140],
        [40.4302, -3.7147], [40.4330, -3.7170], [40.4349, -3.7191]]),
    ("m-30", "M-30", "trafico", [[40.4770, -3.6900], [40.4640, -3.6650], [40.4450, -3.6575],
        [40.4290, -3.6575], [40.4120, -3.6600], [40.3960, -3.6700], [40.3870, -3.6890],
        [40.3990, -3.7190], [40.4130, -3.7240], [40.4290, -3.7280], [40.4430, -3.7240],
        [40.4590, -3.7130]]),
    ("serrano", "Calle de Serrano", "mixta", [[40.4225, -3.6875], [40.4270, -3.6870], [40.4320, -3.6862],
        [40.4375, -3.6855], [40.4430, -3.6845]]),
    ("prado-recoletos", "Paseo del Prado - Recoletos", "trafico", [[40.4065, -3.6915], [40.4115, -3.6925],
        [40.4150, -3.6935], [40.4193, -3.6931], [40.4225, -3.6910], [40.4252, -3.6905]]),
    ("atocha", "Calle de Atocha", "mixta", [[40.4147, -3.7020], [40.4128, -3.6990], [40.4105, -3.6955],
        [40.4085, -3.6932], [40.4068, -3.6918]]),
    ("mayor", "Calle Mayor", "mixta", [[40.4169, -3.7035], [40.4160, -3.7060], [40.4155, -3.7085],
        [40.4153, -3.7110], [40.4154, -3.7140]]),
    ("bravo-murillo", "Calle de Bravo Murillo", "trafico", [[40.4328, -3.7036], [40.4390, -3.7030],
        [40.4468, -3.7030], [40.4540, -3.7000], [40.4600, -3.6960], [40.4645, -3.6930]]),
    ("arturo-soria", "Calle de Arturo Soria", "mixta", [[40.4430, -3.6460], [40.4490, -3.6450],
        [40.4550, -3.6470], [40.4620, -3.6490], [40.4700, -3.6520]]),
    ("avenida-america", "Avenida de América", "trafico", [[40.4398, -3.6855], [40.4396, -3.6820],
        [40.4391, -3.6790], [40.4388, -3.6767], [40.4400, -3.6730]]),
    ("toledo", "Calle de Toledo", "mixta", [[40.4150, -3.7078], [40.4125, -3.7090], [40.4100, -3.7100],
        [40.4075, -3.7112]]),
    ("odonnell", "Calle de O'Donnell", "mixta", [[40.4222, -3.6755], [40.4210, -3.6700], [40.4205, -3.6660],
        [40.4212, -3.6615], [40.4228, -3.6565]]),
    ("doctor-esquerdo", "Calle del Doctor Esquerdo", "mixta", [[40.4235, -3.6690], [40.4205, -3.6698],
        [40.4150, -3.6712], [40.4090, -3.6735], [40.4050, -3.6745]]),
    ("extremadura", "Paseo de Extremadura", "trafico", [[40.4150, -3.7240], [40.4100, -3.7300],
        [40.4040, -3.7390], [40.3960, -3.7490], [40.3880, -3.7580]]),
]

WMO = {0: "Despejado", 1: "Mayormente despejado", 2: "Parcialmente nuboso", 3: "Nubes", 45: "Niebla",
       48: "Niebla con escarcha", 51: "Llovizna", 53: "Llovizna", 55: "Llovizna intensa",
       56: "Llovizna helada", 57: "Llovizna helada", 61: "Lluvia débil", 63: "Lluvia", 65: "Lluvia fuerte",
       66: "Lluvia helada", 67: "Lluvia helada", 71: "Nieve débil", 73: "Nieve", 75: "Nieve fuerte",
       77: "Nieve en granos", 80: "Chubascos", 81: "Chubascos", 82: "Chubascos fuertes",
       85: "Chubascos de nieve", 86: "Chubascos de nieve", 95: "Tormenta", 96: "Tormenta con granizo",
       99: "Tormenta con granizo"}


def fallo(msg):
    """Error crítico: mensaje claro y salida distinta de cero."""
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def descargar(url, reintentos=4, timeout=120):
    """GET con reintentos y espera progresiva; devuelve bytes."""
    ultimo = None
    for i in range(reintentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dashboard-aire-madrid/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            ultimo = e
            if e.code == 400:
                break
            time.sleep(2 + 4 * i)
        except Exception as e:  # red, timeout...
            ultimo = e
            time.sleep(2 + 4 * i)
    raise RuntimeError("%s -> %s" % (url[:90], ultimo))


def num(s):
    try:
        return float(str(s).replace(",", "."))
    except (ValueError, TypeError):
        return None


def r1(x):
    return None if x is None else round(x + 0.0, 1)


def haversine(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def punto_medio(coords):
    """Punto situado a la mitad de la longitud de la polilínea."""
    tramos = [haversine(coords[i], coords[i + 1]) for i in range(len(coords) - 1)]
    mitad = sum(tramos) / 2
    acc = 0.0
    for i, t in enumerate(tramos):
        if acc + t >= mitad and t > 0:
            f = (mitad - acc) / t
            return [coords[i][0] + f * (coords[i + 1][0] - coords[i][0]),
                    coords[i][1] + f * (coords[i + 1][1] - coords[i][1])]
        acc += t
    return coords[len(coords) // 2]


def longitud_km(coords):
    return sum(haversine(coords[i], coords[i + 1]) for i in range(len(coords) - 1))


def punto_representativo(lineas):
    """Punto de la línea más larga más cercano al centroide (ponderado por longitud) de toda
    la geometría de la calle: queda en la zona central de la calle aunque esté fragmentada."""
    sx = sy = sw = 0.0
    for l in lineas:
        for a, b in zip(l, l[1:]):
            w = haversine(a, b)
            sx += w * (a[0] + b[0]) / 2
            sy += w * (a[1] + b[1]) / 2
            sw += w
    larga = max(lineas, key=longitud_km)
    if sw == 0:
        return punto_medio(larga)
    c = (sx / sw, sy / sw)
    k = math.cos(math.radians(c[0]))
    mejor, pm = 1e18, larga[0]
    for a, b in zip(larga, larga[1:]):          # proyección sobre cada segmento (plano local)
        dx, dy = (b[0] - a[0]), (b[1] - a[1]) * k
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 == 0 else max(0.0, min(1.0, (((c[0] - a[0]) * dx) + ((c[1] - a[1]) * k * dy)) / l2))
        p = [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
        d = (p[0] - c[0]) ** 2 + ((p[1] - c[1]) * k) ** 2
        if d < mejor:
            mejor, pm = d, p
    return pm


def cargar_calles():
    """Devuelve (calles, lineas_por_id, puntos): usa la geometría real de OpenStreetMap
    (calles_geometria.json) y, si falta una calle o el fichero, el trazado manual de respaldo."""
    real = {}
    if os.path.exists(GEOMETRIA):
        try:
            with open(GEOMETRIA, encoding="utf-8") as fh:
                real = json.load(fh)
        except (OSError, ValueError) as e:
            print("AVISO: no se pudo leer %s (%s); se usa el trazado manual." % (GEOMETRIA, e))
    else:
        print("AVISO: no existe calles_geometria.json; se usa el trazado manual.")
    calles, lineas_id, puntos = [], {}, []
    for cid, nombre, tipo, manual in CALLES:
        lineas = [l for l in real.get(cid, {}).get("lineas", []) if len(l) > 1]
        if lineas:
            larga = max(lineas, key=longitud_km)
            puntos.append(punto_representativo(lineas))
        else:
            print("AVISO: sin geometría real para %s; se usa el trazado manual." % cid)
            lineas, larga = [manual], manual
            puntos.append(punto_medio(manual))
        calles.append((cid, nombre, tipo, larga))
        lineas_id[cid] = lineas
    return calles, lineas_id, puntos


# ---------------------------------------------------------------- Fuentes
def leer_estaciones():
    txt = descargar(URL_ESTACIONES).decode("utf-8-sig")
    filas = list(csv.reader(io.StringIO(txt), delimiter=";"))
    cab = [c.strip() for c in filas[0]]
    est = {}
    for f in filas[1:]:
        if len(f) < len(cab) - 1:
            continue
        d = dict(zip(cab, f))
        lat, lon = num(f[-1]), num(f[-2])
        if lat is None or lon is None:
            continue
        cod = d["CODIGO"].strip()
        est[cod] = {"codigo": cod, "nombre": d["ESTACION"].strip(), "tipo_cod": d["COD_TIPO"].strip(),
                    "tipo": d["NOM_TIPO"].strip(), "lat": lat, "lon": lon,
                    "mide": [p for p in POLS if d.get(COL_EST[p], "").strip().upper() == "X"]}
    if not est:
        fallo("No se pudieron interpretar las estaciones de control del aire.")
    return est


def hora_str(d, h):
    """Marca temporal local 'YYYY-MM-DDTHH:00' para la hora de inicio (Hnn -> hora nn-1)."""
    return "%sT%02d:00" % (d, h)


def filas_horarias(texto):
    """Itera (estacion, pol, fecha 'YYYY-MM-DD', [(hora_inicio, valor|None)...])."""
    lector = csv.reader(io.StringIO(texto), delimiter=";")
    next(lector, None)
    for f in lector:
        if len(f) < 8 + 48:
            continue
        try:
            mag = int(f[3])
        except ValueError:
            continue
        pol = MAGNITUDES.get(mag)
        if not pol:
            continue
        cod = "28079%03d" % int(f[2])
        fecha = "%04d-%02d-%02d" % (int(f[5]), int(f[6]), int(f[7]))
        horas = []
        for h in range(24):
            v, ok = f[8 + 2 * h], f[9 + 2 * h].strip().upper()
            val = num(v) if ok == "V" else None
            horas.append((h, val))
        yield cod, pol, fecha, horas


def leer_tiempo_real(hoy):
    txt = descargar(URL_TIEMPO_REAL).decode("utf-8-sig")
    obs = {}
    hoy_s = hoy.isoformat()
    for cod, pol, fecha, horas in filas_horarias(txt):
        if fecha != hoy_s:
            continue
        obs[(cod, pol)] = {hora_str(fecha, h): v for h, v in horas if v is not None}
    if not obs:
        fallo("El CSV de tiempo real no contiene datos de hoy.")
    return obs


def leer_historico(hoy):
    """Histórico horario anual (Ayuntamiento de Madrid). No crítico: devuelve {} si falla."""
    try:
        txt = descargar(URL_HISTORICO, timeout=300).decode("utf-8-sig")
    except Exception as e:
        print("AVISO: histórico horario no disponible (%s); se calibra solo con tiempo real." % e)
        return {}
    ini = (hoy - timedelta(days=PAST_CAMS_EST)).isoformat()
    obs = {}
    for cod, pol, fecha, horas in filas_horarias(txt):
        if fecha < ini or fecha >= hoy.isoformat():
            continue
        d = obs.setdefault((cod, pol), {})
        for h, v in horas:
            if v is not None:
                d[hora_str(fecha, h)] = v
    return obs


def pedir_cams(puntos, past_days, forecast_days):
    """CAMS (Open-Meteo) por lotes. Devuelve lista de {pol: {tiempo: valor}} alineada con 'puntos'."""
    res = []
    lote = 8
    for i in range(0, len(puntos), lote):
        sub = puntos[i:i + lote]
        q = urllib.parse.urlencode({
            "latitude": ",".join("%.4f" % p[0] for p in sub),
            "longitude": ",".join("%.4f" % p[1] for p in sub),
            "hourly": ",".join(CAMS_VAR[p] for p in POLS),
            "past_days": past_days, "forecast_days": forecast_days, "timezone": "Europe/Madrid"})
        try:
            js = json.loads(descargar(URL_CAMS + "?" + q, timeout=180))
        except Exception as e:
            fallo("Open-Meteo calidad del aire (CAMS) no disponible: %s" % e)
        if isinstance(js, dict):
            js = [js]
        for item in js:
            h = item["hourly"]
            serie = {}
            for p in POLS:
                vals = h.get(CAMS_VAR[p], [])
                serie[p] = {t: v for t, v in zip(h["time"], vals) if v is not None}
            res.append(serie)
        time.sleep(1)
    if len(res) != len(puntos):
        fallo("Respuesta de CAMS incompleta (%d de %d puntos)." % (len(res), len(puntos)))
    return res


def pedir_meteo(past_days, forecast_days):
    horarias = ["temperature_2m", "wind_speed_10m", "precipitation", "boundary_layer_height"]
    diarias = ["temperature_2m_max", "temperature_2m_min", "precipitation_sum", "wind_speed_10m_max", "weather_code"]

    def llamar(hor, dia):
        q = urllib.parse.urlencode({
            "latitude": 40.4168, "longitude": -3.7038, "hourly": ",".join(hor), "daily": ",".join(dia),
            "past_days": past_days, "forecast_days": forecast_days, "timezone": "Europe/Madrid"})
        return json.loads(descargar(URL_METEO + "?" + q))

    try:
        js = llamar(horarias, diarias)
    except Exception:
        # Se descartan las variables que den error
        hor = []
        for v in horarias:
            try:
                llamar([v], ["weather_code"])
                hor.append(v)
            except Exception:
                print("AVISO: variable meteorológica no disponible: " + v)
        dia = []
        for v in diarias:
            try:
                llamar(["temperature_2m"], [v])
                dia.append(v)
            except Exception:
                print("AVISO: variable diaria no disponible: " + v)
        try:
            js = llamar(hor or ["temperature_2m"], dia or ["weather_code"])
        except Exception as e:
            fallo("Open-Meteo meteorología no disponible: %s" % e)
    return js


# ---------------------------------------------------------------- Álgebra mínima
def resolver(A, b):
    """Eliminación gaussiana con pivote parcial."""
    n = len(b)
    M = [fila[:] + [b[i]] for i, fila in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12:
            M[p][c] = 1e-12
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][k] * x[k] for k in range(i + 1, n))) / M[i][i]
    return x


def es_inactivo(dt):
    return dt.weekday() >= 5 or (dt.month, dt.day) in FESTIVOS_FIJOS


def variables(t, meteo, usar):
    """Vector de variables explicativas para la marca temporal t (str) o None si faltan datos."""
    dt = datetime.strptime(t, "%Y-%m-%dT%H:%M")
    x = [0.0] * 5
    bloque = dt.hour // 4
    if bloque > 0:
        x[bloque - 1] = 1.0
    x.append(1.0 if es_inactivo(dt) else 0.0)
    for v in usar:
        val = meteo.get(v, {}).get(t)
        if val is None:
            return None
        if v == "boundary_layer_height":
            val = math.log(max(val, 10.0))
        elif v == "precipitation":
            val = min(val, 10.0)
        x.append(val)
    return x


def ajustar(filas, ys, lam=1e-3):
    """Regresión log-lineal por MCO (ecuaciones normales con ligera regularización).
    Devuelve modelo (medias, desv, beta, suavizado) o None si no hay datos suficientes."""
    n = len(filas)
    k = len(filas[0]) if n else 0
    if n < 3 * (k + 1):
        return None
    medias = [statistics.fmean(f[j] for f in filas) for j in range(k)]
    desv = [statistics.pstdev([f[j] for f in filas]) or 1.0 for j in range(k)]
    X = [[1.0] + [(f[j] - medias[j]) / desv[j] for j in range(k)] for f in filas]
    z = [math.log(y + 1.0) for y in ys]
    m = k + 1
    A = [[0.0] * m for _ in range(m)]
    b = [0.0] * m
    for xr, zr in zip(X, z):
        for i in range(m):
            b[i] += xr[i] * zr
            xi = xr[i]
            for j in range(i, m):
                A[i][j] += xi * xr[j]
    for i in range(m):
        for j in range(i):
            A[i][j] = A[j][i]
        if i > 0:
            A[i][i] += lam * n
    beta = resolver(A, b)
    res = [zr - sum(bi * xi for bi, xi in zip(beta, xr)) for xr, zr in zip(X, z)]
    suav = statistics.fmean(math.exp(r) for r in res)  # corrección de retransformación (Duan)
    return (medias, desv, beta, suav)


def predecir(modelo, x):
    medias, desv, beta, suav = modelo
    z = beta[0] + sum(beta[j + 1] * (x[j] - medias[j]) / desv[j] for j in range(len(x)))
    return max(0.0, math.exp(z) * suav - 1.0)


# ---------------------------------------------------------------- Principal
def main():
    ahora = datetime.now(TZ)
    hoy = ahora.date()
    # Eje temporal: hoy .. hoy+6, ampliado hasta el lunes siguiente si hiciera falta
    fin = hoy + timedelta(days=6)
    while fin.weekday() != 0 and (fin - hoy).days < 6:
        fin += timedelta(days=1)
    if fin < hoy + timedelta(days=6):
        fin = hoy + timedelta(days=6)
    ndias = (fin - hoy).days + 1
    fechas = [hoy + timedelta(days=i) for i in range(ndias)]
    tiempo = ["%sT%02d:00" % (f.isoformat(), h) for f in fechas for h in range(24)]
    n = len(tiempo)
    idx_t = {t: i for i, t in enumerate(tiempo)}
    inicio_eje = datetime.combine(hoy, datetime.min.time())
    print("Eje temporal: %s .. %s (%d horas)" % (tiempo[0], tiempo[-1], n))

    print("Descargando estaciones y mediciones...")
    try:
        estaciones = leer_estaciones()
        obs_rt = leer_tiempo_real(hoy)
    except RuntimeError as e:
        fallo("Fuente del Ayuntamiento de Madrid no disponible: %s" % e)
    obs_hist = leer_historico(hoy)
    hist_ok = bool(obs_hist)

    # Observaciones combinadas por (estación, contaminante): histórico + hoy (tiempo real)
    obs = {}
    for clave in set(obs_hist) | set(obs_rt):
        d = dict(obs_hist.get(clave, {}))
        d.update(obs_rt.get(clave, {}))
        obs[clave] = d
    est_usadas = sorted({c for (c, p) in obs if c in estaciones})
    for c in est_usadas:
        for p in POLS:
            if (c, p) in obs and p not in estaciones[c]["mide"]:
                estaciones[c]["mide"].append(p)

    # CAMS en estaciones y puntos medios de calles
    calles_def, lineas_calles, calles_pm = cargar_calles()
    puntos = [[estaciones[c]["lat"], estaciones[c]["lon"]] for c in est_usadas] + calles_pm
    print("Descargando CAMS (%d puntos)..." % len(puntos))
    cams_est_all = pedir_cams(puntos[:len(est_usadas)], PAST_CAMS_EST, ndias)
    cams_cal_all = pedir_cams(puntos[len(est_usadas):], PAST_REG, ndias)
    cams_est = dict(zip(est_usadas, cams_est_all))

    print("Descargando meteorología...")
    mjs = pedir_meteo(PAST_REG, ndias)
    mh = mjs["hourly"]
    usar = [v for v in ("wind_speed_10m", "precipitation", "boundary_layer_height")
            if v in mh and any(x is not None for x in mh[v])]
    meteo = {v: {t: x for t, x in zip(mh["time"], mh[v]) if x is not None} for v in mh if v != "time"}
    md = mjs["daily"]

    # ---- Calibración por estación (ventana: últimos 30 días con observación)
    todas_t = [t for d in obs.values() for t in d]
    if not todas_t:
        fallo("No hay observaciones para calibrar.")
    ult_obs = max(t[:10] for t in todas_t if t[:10] < hoy.isoformat()) if hist_ok else hoy.isoformat()
    ult_d = date.fromisoformat(ult_obs)
    ini_calib = (ult_d - timedelta(days=VENTANA_CALIB - 1)).isoformat()
    corte_val = (ult_d - timedelta(days=HOLDOUT - 1)).isoformat()  # inicio del tramo de validación
    print("Última fecha con histórico: %s (calibración desde %s)" % (ult_obs if hist_ok else "solo hoy", ini_calib))

    def pares(c, p, desde, hasta):
        o, cm = obs.get((c, p), {}), cams_est[c][p]
        return [(o[t], cm[t]) for t in o if desde <= t[:10] <= hasta and t in cm]

    def factor_de(pr):
        if len(pr) < 24:
            return None
        mc = statistics.fmean(c for _, c in pr)
        if mc <= 0:
            return None
        return min(FACTOR_MAX, max(FACTOR_MIN, statistics.fmean(o for o, _ in pr) / mc))

    fac_est = {}
    n_par = {}
    for c in est_usadas:
        for p in POLS:
            pr = pares(c, p, ini_calib, "9999")
            f = factor_de(pr)
            if f is not None:
                fac_est[(c, p)] = f
                n_par[(c, p)] = len(pr)

    # Validación CAMS calibrado vs observaciones (fuera de muestra: factor con días previos)
    val_cams = {p: {"ae": 0.0, "se": 0.0, "n": 0, "ae_raw": 0.0, "se_raw": 0.0} for p in POLS}
    if hist_ok:
        dia_antes = (date.fromisoformat(corte_val) - timedelta(days=1)).isoformat()
        for c in est_usadas:
            for p in POLS:
                f = factor_de(pares(c, p, ini_calib, dia_antes)) or 1.0
                for o, cm in pares(c, p, corte_val, ult_obs):
                    v = val_cams[p]
                    v["ae"] += abs(cm * f - o)
                    v["se"] += cm * f - o
                    v["ae_raw"] += abs(cm - o)
                    v["se_raw"] += cm - o
                    v["n"] += 1

    # ---- Calles: estaciones de referencia y factor
    calles_out = []
    sel_calles = []
    for (cid, nombre, tipo, coords), pm in zip(calles_def, calles_pm):
        refs, fac = {}, {}
        for p in POLS:
            cand = [(haversine(pm, [estaciones[c]["lat"], estaciones[c]["lon"]]), c)
                    for c in est_usadas if (c, p) in fac_est]
            cand.sort()
            if tipo == "trafico" and p != "o3":
                ut = [x for x in cand if estaciones[x[1]]["tipo_cod"] == "UT" and x[0] <= 6.0]
                otros = [x for x in cand if x not in ut]
                cand = (ut + otros)[:2] if len(ut) < 2 else ut[:2]
            else:
                cand = cand[:2]
            if not cand:
                refs[p], fac[p] = [], 1.0
                continue
            w = [1.0 / max(d, 0.3) for d, _ in cand]
            sw = sum(w)
            refs[p] = [{"codigo": c, "nombre": estaciones[c]["nombre"], "km": round(d, 1),
                        "peso": round(wi / sw, 2)} for (d, c), wi in zip(cand, w)]
            fac[p] = sum(fac_est[(c, p)] * wi / sw for (d, c), wi in zip(cand, w))
        sel_calles.append((refs, fac))

    # ---- Series de calle calibradas + regresión
    val_reg = {p: {"ae": 0.0, "se": 0.0, "n": 0} for p in POLS}
    inicio_val = inicio_eje - timedelta(days=HOLDOUT)
    fuente_hora = [[False] * n for _ in calles_def]  # True si la hora proviene de CAMS (idéntica para todos los contaminantes)
    for ci, (cid, nombre, tipo, coords) in enumerate(calles_def):
        refs, fac = sel_calles[ci]
        horas = {}
        cams_c = cams_cal_all[ci]
        for p in POLS:
            serie = {t: v * fac[p] for t, v in cams_c[p].items()}
            # Entrenamiento: horas pasadas con CAMS y meteorología completa
            tr_t, tr_x, tr_y = [], [], []
            for t, y in serie.items():
                if datetime.strptime(t, "%Y-%m-%dT%H:%M") >= inicio_eje:
                    continue
                x = variables(t, meteo, usar)
                if x is not None:
                    tr_t.append(t); tr_x.append(x); tr_y.append(y)
            modelo = ajustar(tr_x, tr_y)
            if modelo is None:
                fallo("Datos insuficientes para la regresión de %s (%s)." % (nombre, p))
            # Validación: ajustar sin los últimos 7 días
            sub = [(x, y) for t, x, y in zip(tr_t, tr_x, tr_y)
                   if datetime.strptime(t, "%Y-%m-%dT%H:%M") < inicio_val]
            mod_v = ajustar([a for a, _ in sub], [b for _, b in sub])
            if mod_v:
                for t, x, y in zip(tr_t, tr_x, tr_y):
                    if datetime.strptime(t, "%Y-%m-%dT%H:%M") >= inicio_val:
                        e = predecir(mod_v, x) - y
                        v = val_reg[p]
                        v["ae"] += abs(e); v["se"] += e; v["n"] += 1
            # Pronóstico sobre el eje
            media_x = modelo[0]
            reg = []
            for t in tiempo:
                x = variables(t, meteo, usar)
                if x is None:
                    x = list(media_x)
                reg.append(predecir(modelo, x))
            vals = [serie.get(t) for t in tiempo]
            idx_ok = [i for i, v in enumerate(vals) if v is not None]
            ult = idx_ok[-1] if idx_ok else -1
            salida = []
            for i in range(n):
                if vals[i] is not None:
                    salida.append(vals[i])
                else:
                    v = reg[i]
                    if ult >= 0 and i > ult:
                        v += (vals[ult] - reg[ult]) * max(0.0, 1.0 - (i - ult) / 6.0)  # transición suave
                    salida.append(max(0.0, v))
            horas[p] = [r1(v) for v in salida]
            if p == "no2":
                fuente_hora[ci] = [vals[i] is not None for i in range(n)]
        calles_out.append({
            "id": cid, "nombre": nombre, "tipo": tipo, "coords": coords, "lineas": lineas_calles[cid],
            "estaciones_ref": refs, "factor": {p: round(fac[p], 2) for p in POLS}, "horas": horas})

    # ---- Estaciones (salida)
    est_out = []
    for c in est_usadas:
        e = estaciones[c]
        o24, c24 = {}, {}
        for p in POLS:
            if (c, p) not in obs and p not in e["mide"]:
                continue
            o24[p] = [r1(obs.get((c, p), {}).get(hora_str(hoy.isoformat(), h))) for h in range(24)]
            c24[p] = [r1(cams_est[c][p].get(hora_str(hoy.isoformat(), h))) for h in range(24)]
        if not o24:
            continue
        est_out.append({"codigo": c, "nombre": e["nombre"], "tipo": e["tipo"], "lat": e["lat"], "lon": e["lon"],
                        "contaminantes": [p for p in POLS if p in o24], "obs": o24, "cams": c24})

    # ---- Días
    dias = []
    for k, f in enumerate(fechas):
        cnt = sum(1 for h in range(24) if all(fuente_hora[ci][k * 24 + h] for ci in range(len(calles_def))))
        fuente = "cams" if cnt == 24 else ("estadistico" if cnt == 0 else "mixta")
        conf = "alta" if k == 1 else ("baja" if fuente == "estadistico" else "media")
        if k == 0:
            conf = "alta" if fuente == "cams" else conf
        fs = f.isoformat()
        try:
            j = md["time"].index(fs)
        except ValueError:
            j = None

        def dv(clave, j=j):
            if j is None or clave not in md:
                return None
            return md[clave][j]
        cod = dv("weather_code")
        dias.append({"fecha": fs, "fuente": fuente, "confianza": conf, "tiempo": {
            "t_max": r1(dv("temperature_2m_max")), "t_min": r1(dv("temperature_2m_min")),
            "viento_max_kmh": r1(dv("wind_speed_10m_max")), "lluvia_mm": r1(dv("precipitation_sum")),
            "codigo": None if cod is None else int(cod), "resumen": WMO.get(None if cod is None else int(cod), None)}})

    # ---- Validación
    def fmt(v, claves=("ae", "se")):
        if v["n"] == 0:
            return {"mae": None, "sesgo": None, "n": 0}
        return {"mae": round(v[claves[0]] / v["n"], 1), "sesgo": round(v[claves[1]] / v["n"], 1), "n": v["n"]}

    periodo_reg = "%s a %s" % ((hoy - timedelta(days=HOLDOUT)).isoformat(), (hoy - timedelta(days=1)).isoformat())
    periodo = "Regresión (frente a CAMS calibrado): " + periodo_reg
    if hist_ok:
        periodo += "; CAMS frente a observaciones: %s a %s" % (corte_val, ult_obs)
    regresion = {p: fmt(val_reg[p]) for p in POLS}
    cams_vs_obs = {p: fmt(val_cams[p]) for p in POLS}
    crudo = {p: fmt(val_cams[p], ("ae_raw", "se_raw")) for p in POLS}

    texto_crudo = ", ".join("%s MAE %s" % (CONTAMINANTES[p]["corto"], crudo[p]["mae"]) for p in POLS
                            if crudo[p]["n"])
    metodologia = [
        "El pronóstico base procede del modelo europeo CAMS (Copernicus) vía Open-Meteo, muestreado en un punto representativo del centro de cada calle (geometría real de OpenStreetMap).",
        "Cada calle se calibra con las 2 estaciones de la red municipal más cercanas que miden ese contaminante (preferentemente de tráfico en vías de tráfico), ponderadas por la inversa de la distancia.",
        "Factor de calibración = media observada / media CAMS en las horas con dato válido, acotado entre 0,5 y 3,0 (1,0 si no hay solape).",
        "Cada valor horario Hnn de la red se asigna a la hora de inicio nn-1 (H01 = 00:00 a 01:00).",
        "Más allá del horizonte de CAMS el pronóstico es estadístico: regresión log-lineal por mínimos cuadrados con franja horaria, fin de semana o festivo, viento, precipitación y altura de capa límite, entrenada con los últimos %d días de CAMS calibrado y la meteorología prevista." % PAST_REG,
        "Las primeras 6 horas tras el fin de CAMS se enlazan con la regresión de forma gradual para evitar saltos.",
        "Validación de la regresión: se reservan los últimos %d días, se ajusta con el resto y se compara con el CAMS calibrado (no con mediciones, que no existen para esos días); la meteorología empleada es la analizada, por lo que el error real con previsión meteorológica será algo mayor." % HOLDOUT,
    ]
    if hist_ok:
        metodologia.append(
            "Calibración con el histórico horario municipal (últimos %d días disponibles, hasta %s) más las horas medidas hoy; el histórico se publica con retraso, por lo que faltan los días entre esa fecha y hoy y el factor puede no reflejar la estacionalidad actual." % (VENTANA_CALIB, ult_obs))
        metodologia.append(
            "Validación CAMS calibrado frente a observaciones: factor ajustado con días previos y evaluado en los %d últimos días del histórico (%s a %s). Sin calibrar: %s." % (HOLDOUT, corte_val, ult_obs, texto_crudo or "sin datos"))
    else:
        metodologia.append("No se pudo obtener el histórico horario: la calibración usa solo las horas medidas hoy y no hay validación frente a observaciones.")

    fuentes = [
        {"nombre": "Ayuntamiento de Madrid · Calidad del aire en tiempo real", "url": URL_TIEMPO_REAL, "uso": "Mediciones de hoy y calibración"},
        {"nombre": "Ayuntamiento de Madrid · Calidad del aire. Datos horarios", "url": "https://datos.madrid.es/dataset/201200-0-calidad-aire-horario", "uso": "Histórico horario para calibración y validación"},
        {"nombre": "Ayuntamiento de Madrid · Estaciones de control de la calidad del aire", "url": URL_ESTACIONES, "uso": "Ubicación y tipo de estaciones"},
        {"nombre": "Open-Meteo · Calidad del aire (Copernicus CAMS)", "url": "https://open-meteo.com/en/docs/air-quality-api", "uso": "Pronóstico base de contaminantes"},
        {"nombre": "Open-Meteo · Previsión meteorológica", "url": "https://open-meteo.com/en/docs", "uso": "Tiempo previsto y variables de la regresión"},
        {"nombre": "OpenStreetMap (© colaboradores de OpenStreetMap, ODbL)", "url": "https://www.openstreetmap.org/copyright", "uso": "Geometría de calles y mapa base"},
    ]

    salida = {"generado": ahora.replace(microsecond=0).isoformat(), "zona_horaria": "Europe/Madrid",
              "tiempo": tiempo, "dias": dias, "contaminantes": CONTAMINANTES, "calles": calles_out,
              "estaciones": est_out,
              "validacion": {"periodo": periodo, "regresion": regresion, "cams_vs_obs": cams_vs_obs},
              "metodologia": metodologia, "fuentes": fuentes}

    # ---- Comprobaciones finales
    for c in calles_out:
        for p in POLS:
            if len(c["horas"][p]) != n or any(v is None for v in c["horas"][p]):
                fallo("Serie incompleta en %s/%s." % (c["id"], p))
    os.makedirs(os.path.dirname(os.path.abspath(SALIDA)), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, separators=(",", ":"))

    print("\nGenerado %s (%.0f KB)" % (os.path.abspath(SALIDA), os.path.getsize(SALIDA) / 1024))
    print("Calles: %d | estaciones: %d | horas: %d | variables de regresión: %s" % (len(calles_out), len(est_out), n, ", ".join(usar)))
    for p in POLS:
        v = [x for c in calles_out for x in c["horas"][p]]
        fs = [c["factor"][p] for c in calles_out]
        print("  %-5s min %.1f  máx %.1f  media %.1f | factor %.2f-%.2f | regresión MAE %s sesgo %s (n=%s) | CAMS-obs MAE %s sesgo %s (n=%s)" % (
            p, min(v), max(v), statistics.fmean(v), min(fs), max(fs), regresion[p]["mae"], regresion[p]["sesgo"],
            regresion[p]["n"], cams_vs_obs[p]["mae"], cams_vs_obs[p]["sesgo"], cams_vs_obs[p]["n"]))
    print("Días: " + ", ".join("%s %s/%s" % (d["fecha"][5:], d["fuente"], d["confianza"]) for d in dias))


if __name__ == "__main__":
    main()
