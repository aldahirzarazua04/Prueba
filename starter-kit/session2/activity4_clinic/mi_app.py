"""Actividad 4: Orders Explorer optimizado (mi version de slow_app.py)

Se corre desde la raiz del kit: streamlit run session2/activity4_clinic/mi_app.py

Diagnostico: corri slow_app.py, cambie Region y Status varias veces y revise los
tiempos de la barra lateral. Cada clic tardaba como 6 segundos y casi todo se
iba en estas 3 etapas

1. "3 revenue (row by row)" ~2.5 s
   el apply con axis=1 saca qty * unit_price fila por fila y son 500 mil filas.
   Lo cambie por multiplicar las dos columnas directo

2. "1 load csv" y "2 parse dates" ~0.5 s y ~1.8 s
   Streamlit corre todo el script otra vez con cada clic, entonces volvia a leer
   el CSV de 30 MB y a convertir las fechas aunque los datos nunca cambian.
   Meti la carga en una funcion con @st.cache_data para que solo se haga una vez

3. "7 top customers (loop)" entre 1 y 2 s
   el for pasa por los 500 clientes y en cada vuelta filtra toda la tabla,
   con un groupby sale todo en una sola pasada
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from timing import reset_timings, show_timings, stage  # helper del kit que mide cada etapa

# carpeta raiz del kit (dos niveles arriba de este archivo), de ahi saco data/
KIT = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="Orders Explorer (fast)", layout="wide")
st.title("Orders Explorer (optimizado)")
reset_timings()  # limpia los tiempos del clic anterior


# Mejora 1: cache, aqui va todo lo que no depende de los filtros
# corre la primera vez y despues Streamlit usa lo que ya tenia guardado
@st.cache_data
def load_data():
    with stage("1 load csv"):
        df = pd.read_csv(KIT / "data" / "orders_large.csv")  # 500 mil pedidos

    with stage("2 parse dates"):
        # paso la fecha de texto a datetime y saco el mes tipo "2024-01" para agrupar
        df["order_date"] = pd.to_datetime(df["order_date"])
        df["month"] = df["order_date"].dt.strftime("%Y-%m")

    with stage("3 revenue (vectorizado)"):
        # Mejora 2: antes era un apply fila por fila, ahora multiplico las columnas y ya
        df["revenue"] = df["qty"] * df["unit_price"]

    with stage("4 join sku table"):
        # le pego a cada pedido la categoria de su sku
        skus = pd.read_csv(KIT / "data" / "sku_params.csv")
        df = df.merge(skus[["sku", "category"]], on="sku", how="left")

    return df


df = load_data()

# filtros de la barra lateral, "All" es para no filtrar
region = st.sidebar.selectbox("Region", ["All"] + sorted(df["region"].unique()))
status = st.sidebar.selectbox("Status", ["All"] + sorted(df["status"].unique()))

with stage("5 filter"):
    view = df.copy()  # copia para no tocar el df que viene del cache
    if region != "All":
        view = view[view["region"] == region]
    if status != "All":
        view = view[view["status"] == status]

with stage("6 monthly totals (loop)"):
    # suma del revenue por mes, este lo deje igual porque son pocos meses y casi no tarda
    rows = []
    for m in sorted(view["month"].unique()):
        rows.append({"month": m, "revenue": view[view["month"] == m]["revenue"].sum()})
    monthly = pd.DataFrame(rows)

with stage("7 top customers (groupby)"):
    # Mejora 3: groupby en vez del for, saca el total de cada cliente de un jalon
    totals = view.groupby("customer_id")["revenue"].sum()
    # me quedo con los 10 que mas venden
    top = totals.nlargest(10).rename_axis("customer_id").reset_index()

with stage("8 charts"):
    # linea con el revenue de cada mes y barras con el top 10
    st.plotly_chart(px.line(monthly, x="month", y="revenue", title="Monthly revenue"), width="stretch")
    st.plotly_chart(px.bar(top, x="customer_id", y="revenue", title="Top 10 customers"), width="stretch")

st.caption(f"{len(view):,} orders in view")  # cuantos pedidos quedaron con el filtro
show_timings()  # pinta la tabla de tiempos en la barra lateral
