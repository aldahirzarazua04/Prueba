"""Activity 5 starter: live data with graceful failure.

Run from the kit root: streamlit run session2/activity5_live_data/starter.py

Part A: read the inventory table from the SQLite database through st.connection.
Part B: call a public API (USD->MXN rate), cache it, and handle failures.
"""
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

DB = Path(__file__).resolve().parents[2] / "data" / "supply.db"
FX_URL = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=MXN"  # check it in a browser first

st.set_page_config(page_title="Live data", layout="wide")
st.title("Live data, graceful failure")

# ---------------- Part A: database ----------------
st.header("A. Inventory from the database")
conn = st.connection("supply", type="sql", url=f"sqlite:///{DB}")

# TODO 1: productos que ya estan por debajo de su punto de reorden
sql = """
SELECT sku, warehouse, on_hand, reorder_point
FROM inventory
WHERE on_hand < reorder_point
"""

# TODO 2: si la base falla muestro el error y paro la app, para que no salga el traceback
try:
    below = conn.query(sql, ttl=600)  # ttl=600 guarda el resultado 10 min y no consulta a cada rato
except Exception as e:
    st.error(f"No se pudo leer el inventario de la base de datos: {e}")
    st.stop()

st.caption(f"{len(below)} productos por debajo del punto de reorden")
st.dataframe(below, width="stretch", hide_index=True)

# ---------------- Part B: API ----------------
st.header("B. Exchange rate from a public API")


# TODO 3: pide el tipo de cambio a la API y lo guarda 1 hora en cache
# le paso la url como parametro para que si la cambio el cache no regrese el valor viejo
@st.cache_data(ttl=3600)
def fetch_rate(url):
    resp = requests.get(url, timeout=5)  # timeout para que no se quede colgada si la API no responde
    resp.raise_for_status()  # si regresa 404, 500, etc. lo manda como error
    return resp.json()["rates"]["MXN"]


# TODO 4: si la API falla solo aviso, el inventario de arriba se sigue viendo
try:
    rate = fetch_rate(FX_URL)
    st.metric("USD -> MXN", f"{rate:.4f}")
except requests.RequestException:
    st.warning("Rate unavailable, try again later.")

# TODO 5: en Colab no se puede apagar el wifi, entonces para probar cambie el dominio de
# FX_URL por uno que no existe (https://api.frankfurter-no-existe.dev/...), la pagina
# siguio mostrando el inventario y solo salio el aviso amarillo, sin traceback

# TODO 6: si una API pide llave la leo de .streamlit/secrets.toml con st.secrets,
# nunca la escribo aqui en el codigo. Por ejemplo:
#   headers = {"Authorization": f"Bearer {st.secrets['FX_API_KEY']}"}
#   requests.get(FX_URL, headers=headers, timeout=5)
