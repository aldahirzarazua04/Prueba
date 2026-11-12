"""Actividad 4: Clínica de Rendimiento (Orders Explorer Optimizado)

Se ejecuta desde la raíz del kit: streamlit run session2/activity4_clinic/mi_app.py

Descripción

El archivo corresponde a una copia de slow_app.py, en la que se corrigen los
cuellos de botella que hacían lenta a la aplicación. Para el diagnóstico se
ejecutó slow_app.py, se cambiaron los filtros de Region y Status varias veces y
se revisaron los tiempos por etapa que aparecen en la barra lateral. Cada
interacción tardaba alrededor de 6 segundos, y la mayor parte de ese tiempo se
concentraba en las siguientes tres etapas:

1. Revenue Fila por Fila ("3 revenue (row by row)", ~2.5 s)
   El cálculo de qty * unit_price se realizaba con apply y axis=1, por lo que
   Python recorría los 500,000 registros uno por uno. Por esto, se reemplaza por
   una multiplicación vectorizada de las dos columnas.

2. Carga del CSV y Conversión de Fechas ("1 load csv" ~0.5 s y "2 parse dates" ~1.8 s)
   Streamlit vuelve a ejecutar todo el script con cada interacción, por lo que el
   archivo de 30 MB se leía de nuevo y las fechas se volvían a convertir en cada
   clic, aunque los datos no cambian. Por esto, la carga se agrupa en una función
   con @st.cache_data, para que se realice una sola vez.

3. Top de Clientes con Ciclo ("7 top customers (loop)", entre 1 y 2 s)
   El ciclo for recorría los 500 clientes y, en cada vuelta, filtraba la tabla
   completa. Por esto, se reemplaza por un groupby, que obtiene el total de cada
   cliente en una sola pasada.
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


# Mejora 1. Carga y Preparación de Datos en Caché.
# Solo se ejecuta la primera vez; en las siguientes interacciones se reutiliza el resultado guardado
@st.cache_data
def load_data():
    with stage("1 load csv"):
        df = pd.read_csv(KIT / "data" / "orders_large.csv")

    with stage("2 parse dates"):
        df["order_date"] = pd.to_datetime(df["order_date"])
        df["month"] = df["order_date"].dt.strftime("%Y-%m")

    with stage("3 revenue (vectorizado)"):
        # Mejora 2. Revenue Vectorizado (multiplicación de columnas en lugar de apply)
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
    # Mejora 3. Total por Cliente con groupby (en lugar del ciclo for)
    totals = view.groupby("customer_id")["revenue"].sum()
    top = totals.nlargest(10).rename_axis("customer_id").reset_index()

with stage("8 charts"):
    st.plotly_chart(px.line(monthly, x="month", y="revenue", title="Monthly revenue"), width="stretch")
    st.plotly_chart(px.bar(top, x="customer_id", y="revenue", title="Top 10 customers"), width="stretch")

st.caption(f"{len(view):,} orders in view")
show_timings()
