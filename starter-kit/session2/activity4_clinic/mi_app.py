"""Actividad 4: mi versión optimizada de slow_app.py (Orders Explorer).

Se corre desde la raíz del kit: streamlit run session2/activity4_clinic/mi_app.py

Diagnóstico. Corrí slow_app.py, moví los filtros varias veces y me fijé en los
tiempos de la barra lateral. Cada clic tardaba como 6 segundos y casi todo se iba
en estas tres etapas:

1. "3 revenue (row by row)", ~2.5 s. El apply con axis=1 calcula qty * unit_price
   fila por fila en Python, y son 500 mil filas. Lo cambié por una multiplicación
   de las dos columnas, que pandas hace de golpe.

2. "1 load csv" + "2 parse dates", ~0.5 s y ~1.8 s. Streamlit corre todo el script
   otra vez cada que cambio un filtro, así que volvía a leer el CSV de 30 MB y a
   convertir las fechas aunque los datos son siempre los mismos. Puse la carga en
   una función con @st.cache_data para que se haga una sola vez.

3. "7 top customers (loop)", entre 1 y 2 s. El for pasa por los 500 clientes y en
   cada vuelta filtra la tabla completa (500 filtros sobre todos los pedidos).
   Con un groupby sale en una sola pasada.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from timing import reset_timings, show_timings, stage

KIT = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="Orders Explorer (fast)", layout="wide")
st.title("Orders Explorer (optimizado)")
reset_timings()


# Cambio 1: cache. Aquí va todo lo que no depende de los filtros. La función corre
# la primera vez y en los siguientes clics Streamlit regresa lo que ya tenía guardado
@st.cache_data
def load_data():
    with stage("1 load csv"):
        df = pd.read_csv(KIT / "data" / "orders_large.csv")

    with stage("2 parse dates"):
        df["order_date"] = pd.to_datetime(df["order_date"])
        df["month"] = df["order_date"].dt.strftime("%Y-%m")

    with stage("3 revenue (vectorizado)"):
        # Cambio 2: antes era un apply fila por fila, ahora multiplico las columnas directo
        df["revenue"] = df["qty"] * df["unit_price"]

    with stage("4 join sku table"):
        skus = pd.read_csv(KIT / "data" / "sku_params.csv")
        df = df.merge(skus[["sku", "category"]], on="sku", how="left")

    return df


df = load_data()

region = st.sidebar.selectbox("Region", ["All"] + sorted(df["region"].unique()))
status = st.sidebar.selectbox("Status", ["All"] + sorted(df["status"].unique()))

with stage("5 filter"):
    view = df.copy()
    if region != "All":
        view = view[view["region"] == region]
    if status != "All":
        view = view[view["status"] == status]

with stage("6 monthly totals (loop)"):
    rows = []
    for m in sorted(view["month"].unique()):
        rows.append({"month": m, "revenue": view[view["month"] == m]["revenue"].sum()})
    monthly = pd.DataFrame(rows)

with stage("7 top customers (groupby)"):
    # Cambio 3: groupby en vez del for, suma el revenue de cada cliente de una vez
    totals = view.groupby("customer_id")["revenue"].sum()
    top = totals.nlargest(10).rename_axis("customer_id").reset_index()

with stage("8 charts"):
    st.plotly_chart(px.line(monthly, x="month", y="revenue", title="Monthly revenue"), width="stretch")
    st.plotly_chart(px.bar(top, x="customer_id", y="revenue", title="Top 10 customers"), width="stretch")

st.caption(f"{len(view):,} orders in view")
show_timings()
